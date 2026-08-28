package com.tvs.sentinel.risk;

import java.util.List;

public record RuleEvaluation(int riskScore, String riskLevel, String decision, List<RuleSignal> signals) {}
