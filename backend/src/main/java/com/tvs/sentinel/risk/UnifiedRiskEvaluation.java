package com.tvs.sentinel.risk;

import java.util.List;
import java.util.Map;

public record UnifiedRiskEvaluation(
    String applicationId,
    int riskScore,
    String riskLevel,
    String decision,
    int ruleScore,
    int mlScore,
    double fraudProbability,
    double anomalyScore,
    List<RuleSignal> ruleSignals,
    List<Map<String, Object>> topRiskFactors,
    List<String> humanReadableExplanations,
    String modelVersion
) {}
