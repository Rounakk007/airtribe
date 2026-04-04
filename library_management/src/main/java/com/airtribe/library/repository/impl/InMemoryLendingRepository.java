package com.airtribe.library.repository.impl;

import com.airtribe.library.enums.LendingStatus;
import com.airtribe.library.model.LendingRecord;
import com.airtribe.library.repository.LendingRepository;

import java.util.*;
import java.util.stream.Collectors;

public class InMemoryLendingRepository implements LendingRepository {

    private final Map<String, LendingRecord> store = new HashMap<>();

    @Override
    public void save(LendingRecord record) {
        store.put(record.getRecordId(), record);
    }

    @Override
    public Optional<LendingRecord> findById(String recordId) {
        return Optional.ofNullable(store.get(recordId));
    }

    @Override
    public List<LendingRecord> findByPatronId(String patronId) {
        return store.values().stream()
                .filter(r -> r.getPatronId().equals(patronId))
                .collect(Collectors.toList());
    }

    @Override
    public List<LendingRecord> findByIsbn(String isbn) {
        return store.values().stream()
                .filter(r -> r.getIsbn().equals(isbn))
                .collect(Collectors.toList());
    }

    @Override
    public Optional<LendingRecord> findActiveByIsbn(String isbn) {
        return store.values().stream()
                .filter(r -> r.getIsbn().equals(isbn) && r.getStatus() == LendingStatus.ACTIVE)
                .findFirst();
    }

    @Override
    public List<LendingRecord> findAll() {
        return new ArrayList<>(store.values());
    }
}
