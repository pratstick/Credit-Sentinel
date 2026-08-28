package com.tvs.sentinel.risk;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.tvs.sentinel.domain.ApplicationEntity;
import com.tvs.sentinel.domain.RiskDecisionEntity;
import com.tvs.sentinel.repository.ApplicationRepository;
import com.tvs.sentinel.repository.RiskDecisionRepository;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RuleEvaluationService {
    private final ApplicationRepository applications;
    private final RiskDecisionRepository decisions;
    private final GraphRuleMetricsProvider graphMetrics;
    private final RuleScoringEngine scoring;
    private final ObjectMapper objectMapper;

    public RuleEvaluationService(ApplicationRepository applications, RiskDecisionRepository decisions, GraphRuleMetricsProvider graphMetrics, RuleScoringEngine scoring, ObjectMapper objectMapper) {
        this.applications = applications; this.decisions = decisions; this.graphMetrics = graphMetrics; this.scoring = scoring; this.objectMapper = objectMapper;
    }

    @Transactional
    public RuleEvaluation evaluate(String applicationId) {
        ApplicationEntity application = applications.findById(applicationId).orElseThrow(() -> new IllegalArgumentException("Unknown application: " + applicationId));
        RuleMetrics metrics = graphMetrics.metricsFor(applicationId);
        RuleEvaluation evaluation = scoring.evaluate(metrics);
        RiskDecisionEntity entity = decisions.findFirstByApplication_ApplicationIdAndModelVersion(applicationId, "rules-v1")
            .orElseGet(() -> new RiskDecisionEntity("RD-RULE-" + applicationId, application, 0, "LOW", "APPROVE", "rules-v1", "{}"));
        entity.setRiskScore(evaluation.riskScore());
        entity.setRiskLevel(evaluation.riskLevel());
        entity.setDecision(evaluation.decision());
        entity.setModelVersion("rules-v1");
        entity.setRawFactors(asJson(evaluation, metrics));
        decisions.save(entity);
        return evaluation;
    }

    private String asJson(RuleEvaluation evaluation, RuleMetrics metrics) {
        try { return objectMapper.writeValueAsString(Map.of("signals", evaluation.signals(), "metrics", metrics)); }
        catch (JsonProcessingException exception) { throw new IllegalStateException("Unable to serialize rule explanation", exception); }
    }
}
