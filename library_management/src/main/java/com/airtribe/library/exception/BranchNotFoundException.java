package com.airtribe.library.exception;

public class BranchNotFoundException extends RuntimeException {
    public BranchNotFoundException(String branchId) {
        super("Branch not found with ID: " + branchId);
    }
}
