package com.airtribe.library.repository;

import com.airtribe.library.model.Reservation;

import java.util.List;
import java.util.Optional;

public interface ReservationRepository {
    void save(Reservation reservation);
    Optional<Reservation> findById(String reservationId);
    List<Reservation> findPendingByIsbn(String isbn);
    List<Reservation> findByPatronId(String patronId);
    void deleteById(String reservationId);
}
