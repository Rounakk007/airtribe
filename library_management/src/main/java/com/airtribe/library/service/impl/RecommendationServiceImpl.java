package com.airtribe.library.service.impl;

import com.airtribe.library.exception.PatronNotFoundException;
import com.airtribe.library.model.Book;
import com.airtribe.library.model.Patron;
import com.airtribe.library.repository.BookRepository;
import com.airtribe.library.repository.PatronRepository;
import com.airtribe.library.service.RecommendationService;
import com.airtribe.library.strategy.RecommendationStrategy;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

/**
 * Uses the Strategy pattern — the recommendation algorithm can be swapped at runtime.
 */
public class RecommendationServiceImpl implements RecommendationService {

    private static final Logger logger = LoggerFactory.getLogger(RecommendationServiceImpl.class);

    private final PatronRepository patronRepository;
    private final BookRepository bookRepository;
    private RecommendationStrategy strategy;

    public RecommendationServiceImpl(PatronRepository patronRepository,
                                      BookRepository bookRepository,
                                      RecommendationStrategy strategy) {
        this.patronRepository = patronRepository;
        this.bookRepository = bookRepository;
        this.strategy = strategy;
    }

    @Override
    public List<Book> recommend(String patronId, int limit) {
        Patron patron = patronRepository.findById(patronId)
                .orElseThrow(() -> new PatronNotFoundException(patronId));

        List<Book> recommendations = strategy.recommend(patron, bookRepository.getAll(), limit);
        logger.info("Generated {} recommendation(s) for patron {} using {}",
                recommendations.size(), patronId, strategy.getClass().getSimpleName());
        return recommendations;
    }

    @Override
    public void setStrategy(RecommendationStrategy strategy) {
        logger.info("Recommendation strategy switched to: {}", strategy.getClass().getSimpleName());
        this.strategy = strategy;
    }
}
