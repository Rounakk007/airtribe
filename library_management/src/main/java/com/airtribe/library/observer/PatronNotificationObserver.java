package com.airtribe.library.observer;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Concrete observer that simulates sending a notification to a patron.
 * In a real system this would send an email/SMS.
 */
public class PatronNotificationObserver implements BookAvailabilityObserver {

    private static final Logger logger = LoggerFactory.getLogger(PatronNotificationObserver.class);

    @Override
    public void onBookAvailable(String isbn, String patronId) {
        logger.info("[NOTIFICATION] Patron '{}' — The book with ISBN '{}' is now available for pickup!",
                patronId, isbn);
        // In a real system: emailService.send(...) or smsService.send(...)
    }
}
