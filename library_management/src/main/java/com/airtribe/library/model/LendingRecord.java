package com.airtribe.library.model;

import com.airtribe.library.enums.LendingStatus;

import java.time.LocalDate;

/**
 * Represents a single lending transaction — who borrowed which book and when.
 */
public class LendingRecord {

    private final String recordId;
    private final String isbn;
    private final String patronId;
    private final LocalDate checkoutDate;
    private final LocalDate dueDate;
    private LocalDate returnDate;
    private LendingStatus status;

    public LendingRecord(String recordId, String isbn, String patronId,
                         LocalDate checkoutDate, LocalDate dueDate) {
        this.recordId = recordId;
        this.isbn = isbn;
        this.patronId = patronId;
        this.checkoutDate = checkoutDate;
        this.dueDate = dueDate;
        this.status = LendingStatus.ACTIVE;
    }

    public void markReturned() {
        this.returnDate = LocalDate.now();
        this.status = LendingStatus.RETURNED;
    }

    public void checkOverdue() {
        if (status == LendingStatus.ACTIVE && LocalDate.now().isAfter(dueDate)) {
            this.status = LendingStatus.OVERDUE;
        }
    }

    // Getters
    public String getRecordId() { return recordId; }
    public String getIsbn() { return isbn; }
    public String getPatronId() { return patronId; }
    public LocalDate getCheckoutDate() { return checkoutDate; }
    public LocalDate getDueDate() { return dueDate; }
    public LocalDate getReturnDate() { return returnDate; }
    public LendingStatus getStatus() { return status; }

    @Override
    public String toString() {
        return String.format("LendingRecord[id=%s, isbn=%s, patron=%s, checkout=%s, due=%s, status=%s]",
                recordId, isbn, patronId, checkoutDate, dueDate, status);
    }
}
