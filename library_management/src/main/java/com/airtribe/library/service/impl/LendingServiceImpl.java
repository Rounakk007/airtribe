package com.airtribe.library.service.impl;

import com.airtribe.library.enums.LendingStatus;
import com.airtribe.library.exception.BookNotAvailableException;
import com.airtribe.library.exception.BookNotFoundException;
import com.airtribe.library.exception.PatronNotFoundException;
import com.airtribe.library.model.Book;
import com.airtribe.library.model.EBook;
import com.airtribe.library.model.LendingRecord;
import com.airtribe.library.model.Patron;
import com.airtribe.library.observer.BookAvailabilityPublisher;
import com.airtribe.library.repository.BookRepository;
import com.airtribe.library.repository.LendingRepository;
import com.airtribe.library.repository.PatronRepository;
import com.airtribe.library.repository.ReservationRepository;
import com.airtribe.library.service.LendingService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDate;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

public class LendingServiceImpl implements LendingService {

    private static final Logger logger = LoggerFactory.getLogger(LendingServiceImpl.class);
    private static final int DEFAULT_LOAN_DAYS = 14;

    private final BookRepository bookRepository;
    private final PatronRepository patronRepository;
    private final LendingRepository lendingRepository;
    private final ReservationRepository reservationRepository;
    private final BookAvailabilityPublisher availabilityPublisher;

    public LendingServiceImpl(BookRepository bookRepository,
                               PatronRepository patronRepository,
                               LendingRepository lendingRepository,
                               ReservationRepository reservationRepository,
                               BookAvailabilityPublisher availabilityPublisher) {
        this.bookRepository = bookRepository;
        this.patronRepository = patronRepository;
        this.lendingRepository = lendingRepository;
        this.reservationRepository = reservationRepository;
        this.availabilityPublisher = availabilityPublisher;
    }

    @Override
    public LendingRecord checkoutBook(String isbn, String patronId) {
        Book book = bookRepository.findByIsbn(isbn)
                .orElseThrow(() -> new BookNotFoundException(isbn));
        Patron patron = patronRepository.findById(patronId)
                .orElseThrow(() -> new PatronNotFoundException(patronId));

        if (!book.isAvailable()) {
            logger.warn("Checkout failed — book not available: ISBN={}", isbn);
            throw new BookNotAvailableException(isbn);
        }

        // Mark book unavailable
        if (book instanceof EBook ebook) {
            ebook.incrementUsers();
        } else {
            book.setAvailable(false);
        }
        bookRepository.save(book);

        LendingRecord record = new LendingRecord(
                UUID.randomUUID().toString(),
                isbn,
                patronId,
                LocalDate.now(),
                LocalDate.now().plusDays(DEFAULT_LOAN_DAYS)
        );
        lendingRepository.save(record);

        patron.addActiveLoan(isbn);
        patron.addToHistory(isbn);
        patronRepository.save(patron);

        logger.info("Book checked out: ISBN={}, patron={}, due={}", isbn, patronId, record.getDueDate());
        return record;
    }

    @Override
    public LendingRecord returnBook(String isbn, String patronId) {
        Book book = bookRepository.findByIsbn(isbn)
                .orElseThrow(() -> new BookNotFoundException(isbn));
        Patron patron = patronRepository.findById(patronId)
                .orElseThrow(() -> new PatronNotFoundException(patronId));

        LendingRecord record = lendingRepository.findActiveByIsbn(isbn)
                .orElseThrow(() -> new IllegalStateException("No active lending record for ISBN: " + isbn));

        record.markReturned();
        lendingRepository.save(record);

        if (book instanceof EBook ebook) {
            ebook.decrementUsers();
        } else {
            book.setAvailable(true);
        }
        bookRepository.save(book);

        patron.removeActiveLoan(isbn);
        patronRepository.save(patron);

        logger.info("Book returned: ISBN={}, patron={}", isbn, patronId);

        // Notify first patron in reservation queue (Observer Pattern)
        List<com.airtribe.library.model.Reservation> pending =
                reservationRepository.findPendingByIsbn(isbn);
        if (!pending.isEmpty()) {
            com.airtribe.library.model.Reservation next = pending.get(0);
            availabilityPublisher.notifyBookAvailable(isbn, next.getPatronId());
            next.fulfil();
            reservationRepository.save(next);
        }

        return record;
    }

    @Override
    public List<LendingRecord> getActiveLoansByPatron(String patronId) {
        return lendingRepository.findByPatronId(patronId).stream()
                .filter(r -> r.getStatus() == LendingStatus.ACTIVE)
                .collect(Collectors.toList());
    }

    @Override
    public List<LendingRecord> getAllLendingRecords() {
        return lendingRepository.findAll();
    }
}
