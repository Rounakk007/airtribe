package com.airtribe.library.model;

import com.airtribe.library.enums.ReservationStatus;

import java.time.LocalDateTime;

/**
 * Represents a patron's reservation for a currently borrowed book.
 */
public class Reservation {

    private final String reservationId;
    private final String isbn;
    private final String patronId;
    private final LocalDateTime reservedAt;
    private ReservationStatus status;

    public Reservation(String reservationId, String isbn, String patronId) {
        this.reservationId = reservationId;
        this.isbn = isbn;
        this.patronId = patronId;
        this.reservedAt = LocalDateTime.now();
        this.status = ReservationStatus.PENDING;
    }

    public void fulfil() { this.status = ReservationStatus.FULFILLED; }
    public void cancel() { this.status = ReservationStatus.CANCELLED; }

    // Getters
    public String getReservationId() { return reservationId; }
    public String getIsbn() { return isbn; }
    public String getPatronId() { return patronId; }
    public LocalDateTime getReservedAt() { return reservedAt; }
    public ReservationStatus getStatus() { return status; }

    @Override
    public String toString() {
        return String.format("Reservation[id=%s, isbn=%s, patron=%s, at=%s, status=%s]",
                reservationId, isbn, patronId, reservedAt, status);
    }
}
