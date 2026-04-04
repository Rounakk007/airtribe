package com.airtribe.library.strategy;

import com.airtribe.library.model.Book;
import com.airtribe.library.model.Patron;

import java.util.List;
import java.util.Map;

/**
 * Strategy interface for the Strategy design pattern.
 * Different recommendation algorithms implement this contract.
 */
public interface RecommendationStrategy {
    List<Book> recommend(Patron patron, Map<String, Book> allBooks, int limit);
}
