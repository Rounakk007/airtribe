package com.airtribe.library.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

/**
 * Represents a library branch location.
 * Supports multi-branch extension.
 */
public class Branch {

    private final String branchId;
    private String name;
    private String address;
    private final List<String> bookIsbns; // ISBNs of books held at this branch

    public Branch(String branchId, String name, String address) {
        this.branchId = branchId;
        this.name = name;
        this.address = address;
        this.bookIsbns = new ArrayList<>();
    }

    public void addBook(String isbn) {
        if (!bookIsbns.contains(isbn)) bookIsbns.add(isbn);
    }

    public void removeBook(String isbn) {
        bookIsbns.remove(isbn);
    }

    public boolean hasBook(String isbn) {
        return bookIsbns.contains(isbn);
    }

    // Getters
    public String getBranchId() { return branchId; }
    public String getName() { return name; }
    public String getAddress() { return address; }
    public List<String> getBookIsbns() { return Collections.unmodifiableList(bookIsbns); }

    // Setters
    public void setName(String name) { this.name = name; }
    public void setAddress(String address) { this.address = address; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Branch)) return false;
        Branch branch = (Branch) o;
        return Objects.equals(branchId, branch.branchId);
    }

    @Override
    public int hashCode() {
        return Objects.hash(branchId);
    }

    @Override
    public String toString() {
        return String.format("Branch[id=%s, name=%s, books=%d]", branchId, name, bookIsbns.size());
    }
}
