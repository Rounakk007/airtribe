package com.airtribe.library.repository;

import com.airtribe.library.model.Patron;

import java.util.List;
import java.util.Optional;

public interface PatronRepository {
    void save(Patron patron);
    Optional<Patron> findById(String patronId);
    List<Patron> findAll();
    void deleteById(String patronId);
    boolean existsById(String patronId);
}
