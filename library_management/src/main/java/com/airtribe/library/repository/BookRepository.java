package com.airtribe.library.repository;

import com.airtribe.library.model.Book;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Repository interface for Book persistence operations.
 * Abstracts the data store — adheres to DIP.
 */
public interface BookRepository {
    void save(Book book);
    Optional<Book> findByIsbn(String isbn);
    List<Book> findAll();
    List<Book> findByTitle(String title);
    List<Book> findByAuthor(String author);
    void deleteByIsbn(String isbn);
    boolean existsByIsbn(String isbn);
    Map<String, Book> getAll();
}
