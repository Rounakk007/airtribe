package com.airtribe.taskmaster.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Collections;
import java.util.HashSet;
import java.util.Set;

@Configuration
public class AppConfig {

    @Bean
    public Set<String> tokenBlacklist() {
        return Collections.synchronizedSet(new HashSet<>());
    }
}
