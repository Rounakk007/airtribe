package com.airtribe.library.repository.impl;

import com.airtribe.library.enums.ReservationStatus;
import com.airtribe.library.model.Reservation;
import com.airtribe.library.repository.ReservationRepository;

import java.util.*;
import java.util.stream.Collectors;

public class InMemoryReservationRepository implements ReservationRepository {

    private final Map<String, Reservation> store = new HashMap<>();

    @Override
    public void save(Reservation reservation) {
        store.put(reservation.getReservationId(), reservation);
    }

    @Override
    public Optional<Reservation> findById(String reservationId) {
        return Optional.ofNullable(store.get(reservationId));
    }

    @Override
    public List<Reservation> findPendingByIsbn(String isbn) {
        return store.values().stream()
                .filter(r -> r.getIsbn().equals(isbn) && r.getStatus() == ReservationStatus.PENDING)
                .sorted(Comparator.comparing(Reservation::getReservedAt))
                .collect(Collectors.toList());
    }

    @Override
    public List<Reservation> findByPatronId(String patronId) {
        return store.values().stream()
                .filter(r -> r.getPatronId().equals(patronId))
                .collect(Collectors.toList());
    }

    @Override
    public void deleteById(String reservationId) {
        store.remove(reservationId);
    }
}
