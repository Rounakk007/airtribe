package com.airtribe.library.service;

import com.airtribe.library.model.Book;

import java.util.List;
import java.util.Optional;

public interface BookService {
    void addBook(Book book);
    void removeBook(String isbn);
    void updateBook(String isbn, String title, String author, int publicationYear);
    Optional<Book> findByIsbn(String isbn);
    List<Book> searchByTitle(String title);
    List<Book> searchByAuthor(String author);
    List<Book> getAllBooks();
    List<Book> getAvailableBooks();
}
