package com.airtribe.library.service;

import com.airtribe.library.model.Branch;

import java.util.List;

public interface BranchService {
    void addBranch(Branch branch);
    void transferBook(String isbn, String fromBranchId, String toBranchId);
    List<Branch> getAllBranches();
    Branch getBranch(String branchId);
}
