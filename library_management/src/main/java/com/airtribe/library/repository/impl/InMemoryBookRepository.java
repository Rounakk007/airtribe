package com.airtribe.library.repository.impl;

import com.airtribe.library.model.Book;
import com.airtribe.library.repository.BookRepository;

import java.util.*;
import java.util.stream.Collectors;

public class InMemoryBookRepository implements BookRepository {

    private final Map<String, Book> store = new HashMap<>();

    @Override
    public void save(Book book) {
        store.put(book.getIsbn(), book);
    }

    @Override
    public Optional<Book> findByIsbn(String isbn) {
        return Optional.ofNullable(store.get(isbn));
    }

    @Override
    public List<Book> findAll() {
        return new ArrayList<>(store.values());
    }

    @Override
    public List<Book> findByTitle(String title) {
        return store.values().stream()
                .filter(b -> b.getTitle().toLowerCase().contains(title.toLowerCase()))
                .collect(Collectors.toList());
    }

    @Override
    public List<Book> findByAuthor(String author) {
        return store.values().stream()
                .filter(b -> b.getAuthor().toLowerCase().contains(author.toLowerCase()))
                .collect(Collectors.toList());
    }

    @Override
    public void deleteByIsbn(String isbn) {
        store.remove(isbn);
    }

    @Override
    public boolean existsByIsbn(String isbn) {
        return store.containsKey(isbn);
    }

    @Override
    public Map<String, Book> getAll() {
        return Collections.unmodifiableMap(store);
    }
}
