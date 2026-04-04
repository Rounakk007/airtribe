package com.airtribe.library;

import com.airtribe.library.factory.BookFactory;
import com.airtribe.library.factory.PatronFactory;
import com.airtribe.library.model.*;
import com.airtribe.library.observer.BookAvailabilityPublisher;
import com.airtribe.library.observer.PatronNotificationObserver;
import com.airtribe.library.repository.*;
import com.airtribe.library.repository.impl.*;
import com.airtribe.library.service.*;
import com.airtribe.library.service.impl.*;
import com.airtribe.library.strategy.AuthorBasedStrategy;
import com.airtribe.library.strategy.BorrowingHistoryStrategy;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Entry point demonstrating all Library Management System features:
 * - Book and Patron management via Factory pattern
 * - Checkout and return via LendingService
 * - Reservation + Observer notification
 * - Multi-branch transfer
 * - Recommendations via Strategy pattern
 */
public class LibraryManagementApp {

    private static final Logger logger = LoggerFactory.getLogger(LibraryManagementApp.class);

    public static void main(String[] args) {
        logger.info("=== Library Management System Starting ===");

        // ── Repositories ──────────────────────────────────────────────────
        BookRepository bookRepo         = new InMemoryBookRepository();
        PatronRepository patronRepo     = new InMemoryPatronRepository();
        LendingRepository lendingRepo   = new InMemoryLendingRepository();
        ReservationRepository resRepo   = new InMemoryReservationRepository();
        BranchRepository branchRepo     = new InMemoryBranchRepository();

        // ── Observer setup ────────────────────────────────────────────────
        BookAvailabilityPublisher publisher = new BookAvailabilityPublisher();
        publisher.subscribe(new PatronNotificationObserver());

        // ── Services ──────────────────────────────────────────────────────
        BookService bookService           = new BookServiceImpl(bookRepo);
        PatronService patronService       = new PatronServiceImpl(patronRepo, lendingRepo);
        LendingService lendingService     = new LendingServiceImpl(bookRepo, patronRepo, lendingRepo, resRepo, publisher);
        ReservationService resService     = new ReservationServiceImpl(resRepo, bookRepo, patronRepo);
        BranchService branchService       = new BranchServiceImpl(branchRepo, bookRepo);
        RecommendationService recService  = new RecommendationServiceImpl(patronRepo, bookRepo,
                                                new BorrowingHistoryStrategy());

        // ── Demo ──────────────────────────────────────────────────────────

        // 1. Add books via Factory
        logger.info("--- Adding Books ---");
        Book book1 = BookFactory.createPhysicalBook("978-0-13-468599-1",
                "Effective Java", "Joshua Bloch", 2018, "A1-S3");
        Book book2 = BookFactory.createPhysicalBook("978-0-13-235088-4",
                "Clean Code", "Robert C. Martin", 2008, "A2-S1");
        Book book3 = BookFactory.createPhysicalBook("978-0-13-110362-7",
                "The C Programming Language", "Brian Kernighan", 1988, "B1-S2");
        Book book4 = BookFactory.createEBook("978-0-59-651798-1",
                "Head First Design Patterns", "Eric Freeman", 2004,
                "https://library.example.com/ebooks/head-first-dp", 2);
        Book book5 = BookFactory.createPhysicalBook("978-0-13-235088-9",
                "Refactoring", "Robert C. Martin", 2018, "A2-S4");

        bookService.addBook(book1);
        bookService.addBook(book2);
        bookService.addBook(book3);
        bookService.addBook(book4);
        bookService.addBook(book5);

        // 2. Add patrons via Factory
        logger.info("--- Adding Patrons ---");
        Patron alice = PatronFactory.createWithId("P001", "Alice", "alice@mail.com", "555-0101");
        Patron bob   = PatronFactory.createWithId("P002", "Bob",   "bob@mail.com",   "555-0102");
        Patron carol = PatronFactory.createWithId("P003", "Carol", "carol@mail.com", "555-0103");

        patronService.addPatron(alice);
        patronService.addPatron(bob);
        patronService.addPatron(carol);

        // 3. Search
        logger.info("--- Search Demo ---");
        List<Book> byAuthor = bookService.searchByAuthor("Martin");
        byAuthor.forEach(b -> logger.info("  Found: {}", b));

        List<Book> byTitle = bookService.searchByTitle("Java");
        byTitle.forEach(b -> logger.info("  Found: {}", b));

        // 4. Checkout
        logger.info("--- Checkout Demo ---");
        LendingRecord rec1 = lendingService.checkoutBook("978-0-13-468599-1", "P001");
        logger.info("  Alice borrowed: {}", rec1);

        LendingRecord rec2 = lendingService.checkoutBook("978-0-13-235088-4", "P002");
        logger.info("  Bob borrowed: {}", rec2);

        // 5. Reservation — book already borrowed
        logger.info("--- Reservation Demo ---");
        Reservation reservation = resService.reserveBook("978-0-13-468599-1", "P003");
        logger.info("  Carol reserved: {}", reservation);

        // 6. Return — triggers Observer notification to Carol
        logger.info("--- Return Demo (triggers Observer notification) ---");
        lendingService.returnBook("978-0-13-468599-1", "P001");

        // 7. Update book info
        logger.info("--- Update Book Demo ---");
        bookService.updateBook("978-0-13-235088-4", "Clean Code (2nd Ed.)", null, 0);
        bookService.findByIsbn("978-0-13-235088-4")
                .ifPresent(b -> logger.info("  Updated: {}", b));

        // 8. Patron borrowing history
        logger.info("--- Borrowing History Demo ---");
        List<LendingRecord> history = patronService.getBorrowingHistory("P001");
        history.forEach(r -> logger.info("  History: {}", r));

        // 9. Inventory — available vs borrowed
        logger.info("--- Inventory Demo ---");
        logger.info("  All books: {}", bookService.getAllBooks().size());
        logger.info("  Available books: {}", bookService.getAvailableBooks().size());

        // 10. Multi-branch support
        logger.info("--- Multi-Branch Demo ---");
        Branch main   = new Branch("BR001", "Main Branch",   "123 Library Lane");
        Branch west   = new Branch("BR002", "West Branch",   "456 West Ave");

        main.addBook("978-0-13-110362-7");
        main.addBook("978-0-59-51798-1");

        branchService.addBranch(main);
        branchService.addBranch(west);

        // Assign book to branch
        book3.setBranchId("BR001");
        bookRepo.save(book3);

        branchService.transferBook("978-0-13-110362-7", "BR001", "BR002");
        logger.info("  Branches: {}", branchService.getAllBranches());

        // 11. Recommendation — BorrowingHistoryStrategy
        logger.info("--- Recommendation Demo (BorrowingHistory strategy) ---");
        List<Book> recs = recService.recommend("P002", 3);
        if (recs.isEmpty()) {
            logger.info("  No recommendations yet (Bob's history too limited)");
        } else {
            recs.forEach(b -> logger.info("  Recommended for Bob: {}", b));
        }

        // Switch strategy to AuthorBased
        logger.info("--- Switching to AuthorBased recommendation strategy ---");
        Map<String, Integer> popularity = new HashMap<>();
        popularity.put("Robert C. Martin", 42);
        popularity.put("Joshua Bloch", 35);
        recService.setStrategy(new AuthorBasedStrategy(popularity));

        List<Book> recs2 = recService.recommend("P001", 3);
        recs2.forEach(b -> logger.info("  Recommended for Alice: {}", b));

        logger.info("=== Library Management System Demo Complete ===");
    }
}
