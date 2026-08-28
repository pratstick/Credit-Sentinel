package com.tvs.sentinel.ml;

import java.util.Collections;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

@Service
public class MlServiceClient {
    private static final Logger log = LoggerFactory.getLogger(MlServiceClient.class);

    private final RestTemplate restTemplate;
    private final String baseUrl;

    public MlServiceClient(
            RestTemplateBuilder builder,
            @Value("${sentinel.ml.base-url:http://localhost:8000}") String baseUrl) {
        this.restTemplate = builder.build();
        this.baseUrl = baseUrl;
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> extractFeatures(Map<String, Object> applicationInput) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(applicationInput, headers);
            return restTemplate.postForObject(baseUrl + "/api/v1/features/extract", request, Map.class);
        } catch (Exception e) {
            log.warn("Failed to call ML service feature extraction at {}: {}", baseUrl, e.getMessage());
            return Collections.emptyMap();
        }
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> scoreFeatures(Map<String, Object> graphFeatures) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(graphFeatures, headers);
            return restTemplate.postForObject(baseUrl + "/api/v1/models/score", request, Map.class);
        } catch (Exception e) {
            log.warn("Failed to call ML service model scoring at {}: {}", baseUrl, e.getMessage());
            return Collections.emptyMap();
        }
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> getMetrics() {
        try {
            return restTemplate.getForObject(baseUrl + "/api/v1/models/metrics", Map.class);
        } catch (Exception e) {
            log.warn("Failed to fetch ML service metrics at {}: {}", baseUrl, e.getMessage());
            return Collections.emptyMap();
        }
    }
}
