package com.airtribe.library.observer;

/**
 * Observer interface for the Observer design pattern.
 * Implementations are notified when a reserved book becomes available.
 */
public interface BookAvailabilityObserver {
    void onBookAvailable(String isbn, String patronId);
}
