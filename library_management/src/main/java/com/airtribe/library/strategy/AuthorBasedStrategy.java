package com.airtribe.library.strategy;

import com.airtribe.library.model.Book;
import com.airtribe.library.model.Patron;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.*;
import java.util.stream.Collectors;

/**
 * Recommends books based on most-borrowed authors across all patrons.
 * A popularity-based fallback strategy.
 */
public class AuthorBasedStrategy implements RecommendationStrategy {

    private static final Logger logger = LoggerFactory.getLogger(AuthorBasedStrategy.class);

    private final Map<String, Integer> authorPopularity; // author -> borrow count

    public AuthorBasedStrategy(Map<String, Integer> authorPopularity) {
        this.authorPopularity = authorPopularity;
    }

    @Override
    public List<Book> recommend(Patron patron, Map<String, Book> allBooks, int limit) {
        logger.debug("Generating author-popularity recommendations for patron {}", patron.getPatronId());

        Set<String> alreadyBorrowed = new HashSet<>(patron.getBorrowingHistory());

        return allBooks.values().stream()
                .filter(book -> !alreadyBorrowed.contains(book.getIsbn()))
                .filter(Book::isAvailable)
                .sorted(Comparator.comparingInt(
                        book -> -authorPopularity.getOrDefault(book.getAuthor(), 0)
                ))
                .limit(limit)
                .collect(Collectors.toList());
    }
}
