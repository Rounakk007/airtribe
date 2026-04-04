package com.airtribe.library.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

/**
 * Represents a library member (patron).
 * Tracks personal info and borrowing history.
 */
public class Patron {

    private final String patronId;
    private String name;
    private String email;
    private String phone;
    private final List<String> borrowingHistory; // List of ISBNs
    private final List<String> activeLoans;       // Currently borrowed ISBNs

    public Patron(String patronId, String name, String email, String phone) {
        this.patronId = patronId;
        this.name = name;
        this.email = email;
        this.phone = phone;
        this.borrowingHistory = new ArrayList<>();
        this.activeLoans = new ArrayList<>();
    }

    public void addToHistory(String isbn) {
        if (!borrowingHistory.contains(isbn)) {
            borrowingHistory.add(isbn);
        }
    }

    public void addActiveLoan(String isbn) {
        activeLoans.add(isbn);
    }

    public void removeActiveLoan(String isbn) {
        activeLoans.remove(isbn);
    }

    // Getters
    public String getPatronId() { return patronId; }
    public String getName() { return name; }
    public String getEmail() { return email; }
    public String getPhone() { return phone; }
    public List<String> getBorrowingHistory() { return Collections.unmodifiableList(borrowingHistory); }
    public List<String> getActiveLoans() { return Collections.unmodifiableList(activeLoans); }

    // Setters
    public void setName(String name) { this.name = name; }
    public void setEmail(String email) { this.email = email; }
    public void setPhone(String phone) { this.phone = phone; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Patron)) return false;
        Patron patron = (Patron) o;
        return Objects.equals(patronId, patron.patronId);
    }

    @Override
    public int hashCode() {
        return Objects.hash(patronId);
    }

    @Override
    public String toString() {
        return String.format("Patron[id=%s, name=%s, email=%s, activeLoans=%d]",
                patronId, name, email, activeLoans.size());
    }
}
