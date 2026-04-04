package com.airtribe.library.model;

import com.airtribe.library.enums.BookType;

/**
 * Represents a digital/electronic book.
 * Demonstrates inheritance and polymorphism — EBooks can have multiple
 * simultaneous "copies" tracked via a download limit.
 */
public class EBook extends Book {

    private String downloadUrl;
    private int maxSimultaneousUsers;
    private int currentUsers;

    public EBook(String isbn, String title, String author, int publicationYear,
                 String downloadUrl, int maxSimultaneousUsers) {
        super(isbn, title, author, publicationYear);
        this.downloadUrl = downloadUrl;
        this.maxSimultaneousUsers = maxSimultaneousUsers;
        this.currentUsers = 0;
    }

    @Override
    public BookType getBookType() {
        return BookType.EBOOK;
    }

    @Override
    public boolean isAvailable() {
        return currentUsers < maxSimultaneousUsers;
    }

    @Override
    public String getDisplayInfo() {
        return toString() + String.format(" | Users: %d/%d", currentUsers, maxSimultaneousUsers);
    }

    public void incrementUsers() { currentUsers++; }
    public void decrementUsers() { if (currentUsers > 0) currentUsers--; }

    public String getDownloadUrl() { return downloadUrl; }
    public int getMaxSimultaneousUsers() { return maxSimultaneousUsers; }
    public int getCurrentUsers() { return currentUsers; }
    public void setDownloadUrl(String downloadUrl) { this.downloadUrl = downloadUrl; }
}
