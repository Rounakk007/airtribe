package com.airtribe.library.service;

import com.airtribe.library.model.Reservation;

import java.util.List;

public interface ReservationService {
    Reservation reserveBook(String isbn, String patronId);
    void cancelReservation(String reservationId);
    List<Reservation> getReservationsByPatron(String patronId);
    List<Reservation> getPendingReservationsForBook(String isbn);
}
