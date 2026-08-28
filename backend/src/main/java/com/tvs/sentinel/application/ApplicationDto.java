package com.tvs.sentinel.application;

import java.math.BigDecimal;
import java.time.Instant;

public record ApplicationDto(
    String applicationId,
    String customerId,
    String customerName,
    String dealerId,
    String dealerName,
    String deviceId,
    String mobileId,
    String bankAccountId,
    String locationId,
    String pincode,
    String loanType,
    BigDecimal requestedAmount,
    Integer tenureMonths,
    String applicationStatus,
    Instant createdAt,
    Integer riskScore,
    String riskLevel,
    String decision
) {}
