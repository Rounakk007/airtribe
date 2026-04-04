package com.airtribe.library.observer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.ArrayList;
import java.util.List;

/**
 * Publisher (Subject) in the Observer pattern.
 * Maintains a list of observers and notifies them when a book becomes available.
 */
public class BookAvailabilityPublisher {

    private static final Logger logger = LoggerFactory.getLogger(BookAvailabilityPublisher.class);

    private final List<BookAvailabilityObserver> observers = new ArrayList<>();

    public void subscribe(BookAvailabilityObserver observer) {
        observers.add(observer);
        logger.debug("Observer registered: {}", observer.getClass().getSimpleName());
    }

    public void unsubscribe(BookAvailabilityObserver observer) {
        observers.remove(observer);
    }

    public void notifyBookAvailable(String isbn, String patronId) {
        logger.info("Notifying {} observer(s) that book {} is available for patron {}",
                observers.size(), isbn, patronId);
        for (BookAvailabilityObserver observer : observers) {
            observer.onBookAvailable(isbn, patronId);
        }
    }
}
