package com.airtribe.library.factory;

import com.airtribe.library.model.Patron;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.UUID;

/**
 * Factory for creating Patron instances with auto-generated IDs.
 */
public class PatronFactory {

    private static final Logger logger = LoggerFactory.getLogger(PatronFactory.class);

    private PatronFactory() {}

    public static Patron create(String name, String email, String phone) {
        String patronId = "P-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
        logger.debug("Creating Patron: id={}, name={}", patronId, name);
        return new Patron(patronId, name, email, phone);
    }

    public static Patron createWithId(String patronId, String name, String email, String phone) {
        logger.debug("Creating Patron with explicit id={}, name={}", patronId, name);
        return new Patron(patronId, name, email, phone);
    }
}
