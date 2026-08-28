package com.tvs.sentinel.risk;

public record RuleSignal(String code, int contribution, int observed, int threshold, String description) {}
