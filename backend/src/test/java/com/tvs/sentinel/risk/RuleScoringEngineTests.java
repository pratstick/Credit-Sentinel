package com.tvs.sentinel.risk;

import static org.assertj.core.api.Assertions.assertThat;
import org.junit.jupiter.api.Test;

class RuleScoringEngineTests {
    @Test
    void scoresTheKillerDemoStyleSignalsWithoutGroundTruth() {
        RuleScoringEngine engine = new RuleScoringEngine(new RuleEngineProperties());
        RuleEvaluation result = engine.evaluate(new RuleMetrics(5, 5, 0, 0, 0, "HIGH"));
        assertThat(result.riskScore()).isEqualTo(59);
        assertThat(result.decision()).isEqualTo("REVIEW");
        assertThat(result.signals()).extracting(RuleSignal::code).containsExactlyInAnyOrder("SHARED_DEVICE", "SHARED_MOBILE", "HIGH_RISK_DEALER");
    }

    @Test
    void approvesCleanApplications() {
        RuleEvaluation result = new RuleScoringEngine(new RuleEngineProperties()).evaluate(new RuleMetrics(0, 0, 0, 0, 0, "LOW"));
        assertThat(result.riskScore()).isZero();
        assertThat(result.decision()).isEqualTo("APPROVE");
    }
}
