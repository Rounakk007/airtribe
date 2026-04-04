package com.airtribe.library.repository;

import com.airtribe.library.model.LendingRecord;

import java.util.List;
import java.util.Optional;

public interface LendingRepository {
    void save(LendingRecord record);
    Optional<LendingRecord> findById(String recordId);
    List<LendingRecord> findByPatronId(String patronId);
    List<LendingRecord> findByIsbn(String isbn);
    Optional<LendingRecord> findActiveByIsbn(String isbn);
    List<LendingRecord> findAll();
}
