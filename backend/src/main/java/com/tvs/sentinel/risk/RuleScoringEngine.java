package com.tvs.sentinel.risk;

import java.util.ArrayList;
import java.util.List;
import org.springframework.stereotype.Component;

@Component
public class RuleScoringEngine {
    private final RuleEngineProperties properties;

    public RuleScoringEngine(RuleEngineProperties properties) { this.properties = properties; }

    public RuleEvaluation evaluate(RuleMetrics metrics) {
        List<RuleSignal> signals = new ArrayList<>();
        addIfTriggered(signals, "SHARED_DEVICE", metrics.sharedDeviceApplications(), properties.getSharedDevice(), "Device is shared with other applications");
        addIfTriggered(signals, "SHARED_MOBILE", metrics.sharedMobileApplications(), properties.getSharedMobile(), "Mobile identifier is shared with other applications");
        addIfTriggered(signals, "SHARED_BANK_ACCOUNT", metrics.sharedBankAccountApplications(), properties.getSharedBankAccount(), "Bank account is shared with other applications");
        addIfTriggered(signals, "APPLICATION_VELOCITY", metrics.recentCustomerApplications(), properties.getApplicationVelocity(), "Customer submitted multiple applications in the configured window");
        addIfTriggered(signals, "SERIAL_GUARANTOR", metrics.guaranteedCustomers(), properties.getSerialGuarantor(), "Guarantor backs multiple customers");
        if (properties.getDealer().getHighRiskTiers().contains(metrics.dealerRiskTier())) {
            signals.add(new RuleSignal("HIGH_RISK_DEALER", properties.getDealer().getScore(), 1, 1, "Dealer has a configured high-risk tier"));
        }
        int score = Math.min(100, signals.stream().mapToInt(RuleSignal::contribution).sum());
        String level = score >= properties.getDecision().getDeclineThreshold() ? "CRITICAL" : score >= properties.getDecision().getReviewThreshold() ? "HIGH" : score > 0 ? "MEDIUM" : "LOW";
        String decision = score >= properties.getDecision().getDeclineThreshold() ? "DECLINE" : score >= properties.getDecision().getReviewThreshold() ? "REVIEW" : "APPROVE";
        return new RuleEvaluation(score, level, decision, List.copyOf(signals));
    }

    private static void addIfTriggered(List<RuleSignal> signals, String code, int observed, RuleEngineProperties.Signal rule, String description) {
        if (observed >= rule.getThreshold()) signals.add(new RuleSignal(code, rule.getScore(), observed, rule.getThreshold(), description));
    }
}
