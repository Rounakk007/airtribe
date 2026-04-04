package com.airtribe.library.factory;

import com.airtribe.library.enums.BookType;
import com.airtribe.library.model.Book;
import com.airtribe.library.model.EBook;
import com.airtribe.library.model.PhysicalBook;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Factory design pattern for creating Book instances.
 * Centralises object creation and hides construction details from callers.
 * Adheres to OCP — adding a new book type only requires a new case here.
 */
public class BookFactory {

    private static final Logger logger = LoggerFactory.getLogger(BookFactory.class);

    private BookFactory() {}

    /**
     * Creates a PhysicalBook.
     */
    public static Book createPhysicalBook(String isbn, String title, String author,
                                           int publicationYear, String shelfLocation) {
        logger.debug("Creating PhysicalBook: ISBN={}, title={}", isbn, title);
        return new PhysicalBook(isbn, title, author, publicationYear, shelfLocation);
    }

    /**
     * Creates an EBook with a default max of 3 simultaneous users.
     */
    public static Book createEBook(String isbn, String title, String author,
                                    int publicationYear, String downloadUrl) {
        return createEBook(isbn, title, author, publicationYear, downloadUrl, 3);
    }

    /**
     * Creates an EBook with a specified simultaneous-user limit.
     */
    public static Book createEBook(String isbn, String title, String author,
                                    int publicationYear, String downloadUrl, int maxUsers) {
        logger.debug("Creating EBook: ISBN={}, title={}, maxUsers={}", isbn, title, maxUsers);
        return new EBook(isbn, title, author, publicationYear, downloadUrl, maxUsers);
    }

    /**
     * Generic factory method driven by BookType enum.
     */
    public static Book create(BookType type, String isbn, String title, String author,
                               int publicationYear, String extraInfo) {
        return switch (type) {
            case PHYSICAL -> createPhysicalBook(isbn, title, author, publicationYear, extraInfo);
            case EBOOK    -> createEBook(isbn, title, author, publicationYear, extraInfo);
        };
    }
}
