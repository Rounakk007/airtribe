package com.airtribe.library.service.impl;

import com.airtribe.library.exception.BookAlreadyExistsException;
import com.airtribe.library.exception.BookNotFoundException;
import com.airtribe.library.model.Book;
import com.airtribe.library.repository.BookRepository;
import com.airtribe.library.service.BookService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

public class BookServiceImpl implements BookService {

    private static final Logger logger = LoggerFactory.getLogger(BookServiceImpl.class);

    private final BookRepository bookRepository;

    public BookServiceImpl(BookRepository bookRepository) {
        this.bookRepository = bookRepository;
    }

    @Override
    public void addBook(Book book) {
        if (bookRepository.existsByIsbn(book.getIsbn())) {
            logger.warn("Attempt to add duplicate book ISBN: {}", book.getIsbn());
            throw new BookAlreadyExistsException(book.getIsbn());
        }
        bookRepository.save(book);
        logger.info("Book added: {}", book);
    }

    @Override
    public void removeBook(String isbn) {
        if (!bookRepository.existsByIsbn(isbn)) {
            throw new BookNotFoundException(isbn);
        }
        bookRepository.deleteByIsbn(isbn);
        logger.info("Book removed: ISBN={}", isbn);
    }

    @Override
    public void updateBook(String isbn, String title, String author, int publicationYear) {
        Book book = bookRepository.findByIsbn(isbn)
                .orElseThrow(() -> new BookNotFoundException(isbn));
        if (title != null) book.setTitle(title);
        if (author != null) book.setAuthor(author);
        if (publicationYear > 0) book.setPublicationYear(publicationYear);
        bookRepository.save(book);
        logger.info("Book updated: ISBN={}", isbn);
    }

    @Override
    public Optional<Book> findByIsbn(String isbn) {
        return bookRepository.findByIsbn(isbn);
    }

    @Override
    public List<Book> searchByTitle(String title) {
        List<Book> results = bookRepository.findByTitle(title);
        logger.debug("Search by title '{}' returned {} result(s)", title, results.size());
        return results;
    }

    @Override
    public List<Book> searchByAuthor(String author) {
        List<Book> results = bookRepository.findByAuthor(author);
        logger.debug("Search by author '{}' returned {} result(s)", author, results.size());
        return results;
    }

    @Override
    public List<Book> getAllBooks() {
        return bookRepository.findAll();
    }

    @Override
    public List<Book> getAvailableBooks() {
        return bookRepository.findAll().stream()
                .filter(Book::isAvailable)
                .collect(Collectors.toList());
    }
}
