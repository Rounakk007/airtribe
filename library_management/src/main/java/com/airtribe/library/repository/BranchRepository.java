package com.airtribe.library.repository;

import com.airtribe.library.model.Branch;

import java.util.List;
import java.util.Optional;

public interface BranchRepository {
    void save(Branch branch);
    Optional<Branch> findById(String branchId);
    List<Branch> findAll();
    void deleteById(String branchId);
}
