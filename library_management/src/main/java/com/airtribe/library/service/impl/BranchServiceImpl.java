package com.airtribe.library.service.impl;

import com.airtribe.library.exception.BookNotFoundException;
import com.airtribe.library.exception.BranchNotFoundException;
import com.airtribe.library.model.Book;
import com.airtribe.library.model.Branch;
import com.airtribe.library.repository.BookRepository;
import com.airtribe.library.repository.BranchRepository;
import com.airtribe.library.service.BranchService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

public class BranchServiceImpl implements BranchService {

    private static final Logger logger = LoggerFactory.getLogger(BranchServiceImpl.class);

    private final BranchRepository branchRepository;
    private final BookRepository bookRepository;

    public BranchServiceImpl(BranchRepository branchRepository, BookRepository bookRepository) {
        this.branchRepository = branchRepository;
        this.bookRepository = bookRepository;
    }

    @Override
    public void addBranch(Branch branch) {
        branchRepository.save(branch);
        logger.info("Branch added: {}", branch);
    }

    @Override
    public void transferBook(String isbn, String fromBranchId, String toBranchId) {
        Branch from = branchRepository.findById(fromBranchId)
                .orElseThrow(() -> new BranchNotFoundException(fromBranchId));
        Branch to = branchRepository.findById(toBranchId)
                .orElseThrow(() -> new BranchNotFoundException(toBranchId));
        Book book = bookRepository.findByIsbn(isbn)
                .orElseThrow(() -> new BookNotFoundException(isbn));

        if (!from.hasBook(isbn)) {
            throw new IllegalStateException("Book " + isbn + " is not in branch " + fromBranchId);
        }
        if (!book.isAvailable()) {
            throw new IllegalStateException("Cannot transfer a currently borrowed book: " + isbn);
        }

        from.removeBook(isbn);
        to.addBook(isbn);
        book.setBranchId(toBranchId);

        branchRepository.save(from);
        branchRepository.save(to);
        bookRepository.save(book);

        logger.info("Book transferred: ISBN={}, from={}, to={}", isbn, fromBranchId, toBranchId);
    }

    @Override
    public List<Branch> getAllBranches() {
        return branchRepository.findAll();
    }

    @Override
    public Branch getBranch(String branchId) {
        return branchRepository.findById(branchId)
                .orElseThrow(() -> new BranchNotFoundException(branchId));
    }
}
