package com.airtribe.library.model;

import com.airtribe.library.enums.BookType;

import java.util.Objects;

/**
 * Abstract base class for all book types.
 * Demonstrates abstraction and encapsulation.
 */
public abstract class Book {

    private final String isbn;
    private String title;
    private String author;
    private int publicationYear;
    private String branchId;
    private boolean available;

    protected Book(String isbn, String title, String author, int publicationYear) {
        this.isbn = isbn;
        this.title = title;
        this.author = author;
        this.publicationYear = publicationYear;
        this.available = true;
    }

    public abstract BookType getBookType();

    public abstract String getDisplayInfo();

    // Getters
    public String getIsbn() { return isbn; }
    public String getTitle() { return title; }
    public String getAuthor() { return author; }
    public int getPublicationYear() { return publicationYear; }
    public String getBranchId() { return branchId; }
    public boolean isAvailable() { return available; }

    // Setters
    public void setTitle(String title) { this.title = title; }
    public void setAuthor(String author) { this.author = author; }
    public void setPublicationYear(int publicationYear) { this.publicationYear = publicationYear; }
    public void setBranchId(String branchId) { this.branchId = branchId; }
    public void setAvailable(boolean available) { this.available = available; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Book)) return false;
        Book book = (Book) o;
        return Objects.equals(isbn, book.isbn);
    }

    @Override
    public int hashCode() {
        return Objects.hash(isbn);
    }

    @Override
    public String toString() {
        return String.format("[%s] \"%s\" by %s (%d) - ISBN: %s - %s",
                getBookType(), title, author, publicationYear, isbn,
                available ? "Available" : "Borrowed");
    }
}
