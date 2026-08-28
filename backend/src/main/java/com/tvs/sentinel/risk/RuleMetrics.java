package com.tvs.sentinel.risk;

public record RuleMetrics(int sharedDeviceApplications, int sharedMobileApplications,
                          int sharedBankAccountApplications, int recentCustomerApplications,
                          int guaranteedCustomers, String dealerRiskTier) {}
