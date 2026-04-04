package com.airtribe.library.service;

import com.airtribe.library.model.LendingRecord;
import com.airtribe.library.model.Patron;

import java.util.List;
import java.util.Optional;

public interface PatronService {
    void addPatron(Patron patron);
    void updatePatron(String patronId, String name, String email, String phone);
    Optional<Patron> findById(String patronId);
    List<Patron> getAllPatrons();
    List<LendingRecord> getBorrowingHistory(String patronId);
}
