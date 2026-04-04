package com.airtribe.library.service.impl;

import com.airtribe.library.exception.BookNotFoundException;
import com.airtribe.library.exception.PatronNotFoundException;
import com.airtribe.library.model.Book;
import com.airtribe.library.model.Reservation;
import com.airtribe.library.repository.BookRepository;
import com.airtribe.library.repository.PatronRepository;
import com.airtribe.library.repository.ReservationRepository;
import com.airtribe.library.service.ReservationService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;
import java.util.UUID;

public class ReservationServiceImpl implements ReservationService {

    private static final Logger logger = LoggerFactory.getLogger(ReservationServiceImpl.class);

    private final ReservationRepository reservationRepository;
    private final BookRepository bookRepository;
    private final PatronRepository patronRepository;

    public ReservationServiceImpl(ReservationRepository reservationRepository,
                                   BookRepository bookRepository,
                                   PatronRepository patronRepository) {
        this.reservationRepository = reservationRepository;
        this.bookRepository = bookRepository;
        this.patronRepository = patronRepository;
    }

    @Override
    public Reservation reserveBook(String isbn, String patronId) {
        Book book = bookRepository.findByIsbn(isbn)
                .orElseThrow(() -> new BookNotFoundException(isbn));

        if (!patronRepository.existsById(patronId)) {
            throw new PatronNotFoundException(patronId);
        }

        if (book.isAvailable()) {
            logger.warn("Patron {} tried to reserve available book {}. They should check it out instead.",
                    patronId, isbn);
        }

        Reservation reservation = new Reservation(
                UUID.randomUUID().toString(), isbn, patronId);
        reservationRepository.save(reservation);

        logger.info("Reservation created: patron={}, isbn={}", patronId, isbn);
        return reservation;
    }

    @Override
    public void cancelReservation(String reservationId) {
        Reservation reservation = reservationRepository.findById(reservationId)
                .orElseThrow(() -> new IllegalArgumentException("Reservation not found: " + reservationId));
        reservation.cancel();
        reservationRepository.save(reservation);
        logger.info("Reservation cancelled: id={}", reservationId);
    }

    @Override
    public List<Reservation> getReservationsByPatron(String patronId) {
        return reservationRepository.findByPatronId(patronId);
    }

    @Override
    public List<Reservation> getPendingReservationsForBook(String isbn) {
        return reservationRepository.findPendingByIsbn(isbn);
    }
}
