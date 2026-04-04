package com.airtribe.library.service;

import com.airtribe.library.model.LendingRecord;

import java.util.List;

public interface LendingService {
    LendingRecord checkoutBook(String isbn, String patronId);
    LendingRecord returnBook(String isbn, String patronId);
    List<LendingRecord> getActiveLoansByPatron(String patronId);
    List<LendingRecord> getAllLendingRecords();
}
