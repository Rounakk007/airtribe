package com.airtribe.library.strategy;

import com.airtribe.library.model.Book;
import com.airtribe.library.model.Patron;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.*;
import java.util.stream.Collectors;

/**
 * Recommends books by the same authors the patron has previously borrowed.
 * Implements the Strategy pattern — swappable recommendation algorithm.
 */
public class BorrowingHistoryStrategy implements RecommendationStrategy {

    private static final Logger logger = LoggerFactory.getLogger(BorrowingHistoryStrategy.class);

    @Override
    public List<Book> recommend(Patron patron, Map<String, Book> allBooks, int limit) {
        logger.debug("Generating borrowing-history recommendations for patron {}", patron.getPatronId());

        // Collect authors from the patron's borrowing history
        Set<String> favouriteAuthors = patron.getBorrowingHistory().stream()
                .map(allBooks::get)
                .filter(Objects::nonNull)
                .map(Book::getAuthor)
                .collect(Collectors.toSet());

        if (favouriteAuthors.isEmpty()) {
            logger.debug("Patron {} has no borrowing history — returning empty recommendations",
                    patron.getPatronId());
            return Collections.emptyList();
        }

        // Recommend available books by those authors not yet borrowed
        Set<String> alreadyBorrowed = new HashSet<>(patron.getBorrowingHistory());

        return allBooks.values().stream()
                .filter(book -> favouriteAuthors.contains(book.getAuthor()))
                .filter(book -> !alreadyBorrowed.contains(book.getIsbn()))
                .filter(Book::isAvailable)
                .limit(limit)
                .collect(Collectors.toList());
    }
}
