package com.airtribe.library.model;

import com.airtribe.library.enums.BookType;

/**
 * Represents a physical book in the library.
 * Demonstrates inheritance from the abstract Book class.
 */
public class PhysicalBook extends Book {

    private String shelfLocation;

    public PhysicalBook(String isbn, String title, String author, int publicationYear, String shelfLocation) {
        super(isbn, title, author, publicationYear);
        this.shelfLocation = shelfLocation;
    }

    @Override
    public BookType getBookType() {
        return BookType.PHYSICAL;
    }

    @Override
    public String getDisplayInfo() {
        return toString() + " | Shelf: " + shelfLocation;
    }

    public String getShelfLocation() { return shelfLocation; }
    public void setShelfLocation(String shelfLocation) { this.shelfLocation = shelfLocation; }
}
