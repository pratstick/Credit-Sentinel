package com.tvs.sentinel.risk;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.tvs.sentinel.domain.AlertEntity;
import com.tvs.sentinel.domain.ApplicationEntity;
import com.tvs.sentinel.domain.RiskDecisionEntity;
import com.tvs.sentinel.ml.MlServiceClient;
import com.tvs.sentinel.repository.AlertRepository;
import com.tvs.sentinel.repository.ApplicationRepository;
import com.tvs.sentinel.repository.RiskDecisionRepository;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class UnifiedRiskEngine {
    private final ApplicationRepository applicationRepository;
    private final RiskDecisionRepository decisionRepository;
    private final AlertRepository alertRepository;
    private final RuleEvaluationService ruleEvaluationService;
    private final MlServiceClient mlServiceClient;
    private final ObjectMapper objectMapper;

    public UnifiedRiskEngine(
            ApplicationRepository applicationRepository,
            RiskDecisionRepository decisionRepository,
            AlertRepository alertRepository,
            RuleEvaluationService ruleEvaluationService,
            MlServiceClient mlServiceClient,
            ObjectMapper objectMapper) {
        this.applicationRepository = applicationRepository;
        this.decisionRepository = decisionRepository;
        this.alertRepository = alertRepository;
        this.ruleEvaluationService = ruleEvaluationService;
        this.mlServiceClient = mlServiceClient;
        this.objectMapper = objectMapper;
    }

    @Transactional
    public UnifiedRiskEvaluation evaluate(String applicationId) {
        ApplicationEntity app = applicationRepository.findById(applicationId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Application " + applicationId + " not found"));

        // 1. Layer 1: Rule Engine Evaluation
        RuleEvaluation ruleEval = ruleEvaluationService.evaluate(applicationId);
        int ruleScore = ruleEval.riskScore();

        // 2. Layer 2 & 3: Graph Feature Extraction & ML Scoring via ML Service
        Map<String, Object> appPayload = new HashMap<>();
        appPayload.put("application_id", app.getApplicationId());
        appPayload.put("customer_id", app.getCustomer() != null ? app.getCustomer().getCustomerId() : null);
        appPayload.put("loan_type", app.getLoanType());
        appPayload.put("requested_amount", app.getRequestedAmount() != null ? app.getRequestedAmount().doubleValue() : 100000.0);
        appPayload.put("tenure_months", app.getTenureMonths() != null ? app.getTenureMonths() : 24);
        appPayload.put("monthly_income", app.getCustomer() != null && app.getCustomer().getMonthlyIncome() != null ? app.getCustomer().getMonthlyIncome().doubleValue() : 45000.0);
        appPayload.put("employment_type", app.getCustomer() != null ? app.getCustomer().getEmploymentType() : "SALARIED");
        appPayload.put("device_id", app.getDevice() != null ? app.getDevice().getDeviceId() : null);
        appPayload.put("mobile_id", app.getMobile() != null ? app.getMobile().getMobileId() : null);
        appPayload.put("bank_account_id", app.getBankAccount() != null ? app.getBankAccount().getAccountId() : null);
        appPayload.put("dealer_id", app.getDealer() != null ? app.getDealer().getDealerId() : null);
        appPayload.put("dealer_risk_tier", app.getDealer() != null ? app.getDealer().getRiskTier() : "LOW");
        appPayload.put("location_id", app.getLocation() != null ? app.getLocation().getLocationId() : null);
        appPayload.put("guarantor_customer_id", app.getGuarantorCustomer() != null ? app.getGuarantorCustomer().getCustomerId() : null);
        appPayload.put("created_at", app.getCreatedAt() != null ? app.getCreatedAt().toString() : Instant.now().toString());

        Map<String, Object> features = mlServiceClient.extractFeatures(appPayload);
        Map<String, Object> mlResult = mlServiceClient.scoreFeatures(features);

        int mlScore = 0;
        double fraudProb = 0.0;
        double anomalyScore = 0.0;
        if (mlResult != null && !mlResult.isEmpty()) {
            Object rawMlScore = mlResult.get("ml_risk_score");
            if (rawMlScore instanceof Number n) {
                mlScore = n.intValue();
            }
            Object rawProb = mlResult.get("fraud_probability");
            if (rawProb instanceof Number n) {
                fraudProb = n.doubleValue();
            }
            Object rawAnomaly = mlResult.get("anomaly_score");
            if (rawAnomaly instanceof Number n) {
                anomalyScore = n.doubleValue();
            }
        } else {
            // Fallback to rule score if ML service is unavailable
            mlScore = ruleScore;
            fraudProb = ruleScore / 100.0;
        }

        // 3. Composite Risk Calculation
        int finalScore;
        if (mlScore > 0 && ruleScore > 0) {
            finalScore = Math.min(100, Math.max(ruleScore, (int) Math.round(0.50 * ruleScore + 0.50 * mlScore)));
        } else {
            finalScore = Math.max(ruleScore, mlScore);
        }

        String riskLevel;
        String decision;
        if (finalScore >= 80) {
            riskLevel = "HIGH";
            decision = "DECLINE";
        } else if (finalScore >= 30) {
            riskLevel = finalScore >= 70 ? "HIGH" : "MEDIUM";
            decision = "REVIEW";
        } else {
            riskLevel = "LOW";
            decision = "APPROVE";
        }

        // 4. Generate Human-Readable Explanations
        List<String> explanations = new ArrayList<>();
        for (RuleSignal signal : ruleEval.signals()) {
            explanations.add(signal.description() + " (Observed: " + signal.observed() + ", Impact: +" + signal.contribution() + " pts)");
        }
        if (fraudProb >= 0.70) {
            explanations.add("ML Hybrid Classifier detected high-risk syndicate pattern (" + (int) Math.round(fraudProb * 100) + "% fraud probability)");
        }
        if (anomalyScore >= 0.50) {
            explanations.add("Isolation Anomaly Detector flagged unusual graph topology (Anomaly score: " + anomalyScore + ")");
        }
        if (explanations.isEmpty()) {
            explanations.add("No elevated graph risks or collusive entity connections detected.");
        }

        @SuppressWarnings("unchecked")
        List<Map<String, Object>> topRiskFactors = features != null && features.get("top_risk_factors") instanceof List
                ? (List<Map<String, Object>>) features.get("top_risk_factors")
                : new ArrayList<>();

        // 5. Persist Risk Decision in PostgreSQL
        try {
            Map<String, Object> rawFactors = new HashMap<>();
            rawFactors.put("ruleSignals", ruleEval.signals());
            rawFactors.put("mlScore", mlScore);
            rawFactors.put("fraudProbability", fraudProb);
            rawFactors.put("anomalyScore", anomalyScore);
            rawFactors.put("explanations", explanations);
            rawFactors.put("features", features);

            String jsonFactors = objectMapper.writeValueAsString(rawFactors);
            String decisionId = "DEC-" + applicationId + "-" + System.currentTimeMillis();
            RiskDecisionEntity entity = new RiskDecisionEntity(
                    decisionId,
                    app,
                    finalScore,
                    riskLevel,
                    decision,
                    "sentinel-hybrid-v1",
                    jsonFactors
            );
            decisionRepository.save(entity);
        } catch (Exception e) {
            throw new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, "Failed to persist risk decision", e);
        }

        // 6. Automated Alert Trigger for Elevated Risk
        if (finalScore >= 30) {
            String alertId = "ALT-" + applicationId;
            String alertType = finalScore >= 70 ? "HIGH_RISK_SYNDICATE_LINK" : "SUSPICIOUS_NETWORK_SIGNAL";
            String severity = finalScore >= 70 ? "HIGH" : "MEDIUM";
            String notes = String.join("; ", explanations);

            AlertEntity alert = alertRepository.findById(alertId).orElse(null);
            if (alert == null) {
                alert = new AlertEntity(
                        alertId,
                        alertType,
                        severity,
                        "APPLICATION",
                        applicationId,
                        "OPEN",
                        finalScore,
                        "UNASSIGNED",
                        notes
                );
            } else {
                alert.setRiskScore(finalScore);
                alert.setSeverity(severity);
                alert.setNotes(notes);
                alert.setUpdatedAt(Instant.now());
            }
            alertRepository.save(alert);
        }

        return new UnifiedRiskEvaluation(
                applicationId,
                finalScore,
                riskLevel,
                decision,
                ruleScore,
                mlScore,
                fraudProb,
                anomalyScore,
                ruleEval.signals(),
                topRiskFactors,
                explanations,
                "sentinel-hybrid-v1"
        );
    }
}
