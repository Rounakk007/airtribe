package com.airtribe.library.service;

import com.airtribe.library.model.Book;
import com.airtribe.library.strategy.RecommendationStrategy;

import java.util.List;

public interface RecommendationService {
    List<Book> recommend(String patronId, int limit);
    void setStrategy(RecommendationStrategy strategy);
}
