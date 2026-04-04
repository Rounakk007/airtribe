package com.airtribe.library.service.impl;

import com.airtribe.library.exception.PatronNotFoundException;
import com.airtribe.library.model.LendingRecord;
import com.airtribe.library.model.Patron;
import com.airtribe.library.repository.LendingRepository;
import com.airtribe.library.repository.PatronRepository;
import com.airtribe.library.service.PatronService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;
import java.util.Optional;

public class PatronServiceImpl implements PatronService {

    private static final Logger logger = LoggerFactory.getLogger(PatronServiceImpl.class);

    private final PatronRepository patronRepository;
    private final LendingRepository lendingRepository;

    public PatronServiceImpl(PatronRepository patronRepository, LendingRepository lendingRepository) {
        this.patronRepository = patronRepository;
        this.lendingRepository = lendingRepository;
    }

    @Override
    public void addPatron(Patron patron) {
        patronRepository.save(patron);
        logger.info("Patron added: {}", patron);
    }

    @Override
    public void updatePatron(String patronId, String name, String email, String phone) {
        Patron patron = patronRepository.findById(patronId)
                .orElseThrow(() -> new PatronNotFoundException(patronId));
        if (name != null) patron.setName(name);
        if (email != null) patron.setEmail(email);
        if (phone != null) patron.setPhone(phone);
        patronRepository.save(patron);
        logger.info("Patron updated: id={}", patronId);
    }

    @Override
    public Optional<Patron> findById(String patronId) {
        return patronRepository.findById(patronId);
    }

    @Override
    public List<Patron> getAllPatrons() {
        return patronRepository.findAll();
    }

    @Override
    public List<LendingRecord> getBorrowingHistory(String patronId) {
        if (!patronRepository.existsById(patronId)) {
            throw new PatronNotFoundException(patronId);
        }
        return lendingRepository.findByPatronId(patronId);
    }
}
