package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "fraud_rings")
public class FraudRingEntity {

    @Id
    @Column(name = "ring_id", length = 64, nullable = false)
    private String ringId;

    @Column(name = "ring_name", length = 150, nullable = false)
    private String ringName;

    @Column(name = "pattern_type", length = 50, nullable = false)
    private String patternType;

    @Column(name = "description", columnDefinition = "text")
    private String description;

    @Column(name = "estimated_exposure", precision = 14, scale = 2)
    private BigDecimal estimatedExposure = BigDecimal.ZERO;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    public FraudRingEntity() {}

    public FraudRingEntity(String ringId, String ringName, String patternType, String description, BigDecimal estimatedExposure) {
        this.ringId = ringId;
        this.ringName = ringName;
        this.patternType = patternType;
        this.description = description;
        this.estimatedExposure = estimatedExposure != null ? estimatedExposure : BigDecimal.ZERO;
        this.createdAt = Instant.now();
    }

    public String getRingId() { return ringId; }
    public void setRingId(String ringId) { this.ringId = ringId; }

    public String getRingName() { return ringName; }
    public void setRingName(String ringName) { this.ringName = ringName; }

    public String getPatternType() { return patternType; }
    public void setPatternType(String patternType) { this.patternType = patternType; }

    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }

    public BigDecimal getEstimatedExposure() { return estimatedExposure; }
    public void setEstimatedExposure(BigDecimal estimatedExposure) { this.estimatedExposure = estimatedExposure; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}

