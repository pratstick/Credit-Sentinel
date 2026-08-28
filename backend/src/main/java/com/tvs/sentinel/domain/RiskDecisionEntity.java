package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.Instant;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

@Entity
@Table(name = "risk_decisions")
public class RiskDecisionEntity {

    @Id
    @Column(name = "decision_id", length = 64, nullable = false)
    private String decisionId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "application_id", nullable = false)
    private ApplicationEntity application;

    @Column(name = "risk_score", nullable = false)
    private Integer riskScore;

    @Column(name = "risk_level", length = 50, nullable = false)
    private String riskLevel;

    @Column(name = "decision", length = 50, nullable = false)
    private String decision;

    @Column(name = "model_version", length = 50, nullable = false)
    private String modelVersion;

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "raw_factors", columnDefinition = "jsonb")
    private String rawFactors;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    public RiskDecisionEntity() {}

    public RiskDecisionEntity(String decisionId, ApplicationEntity application, Integer riskScore,
                              String riskLevel, String decision, String modelVersion, String rawFactors) {
        this.decisionId = decisionId;
        this.application = application;
        this.riskScore = riskScore;
        this.riskLevel = riskLevel;
        this.decision = decision;
        this.modelVersion = modelVersion;
        this.rawFactors = rawFactors;
        this.createdAt = Instant.now();
    }

    public String getDecisionId() { return decisionId; }
    public void setDecisionId(String decisionId) { this.decisionId = decisionId; }

    public ApplicationEntity getApplication() { return application; }
    public void setApplication(ApplicationEntity application) { this.application = application; }

    public Integer getRiskScore() { return riskScore; }
    public void setRiskScore(Integer riskScore) { this.riskScore = riskScore; }

    public String getRiskLevel() { return riskLevel; }
    public void setRiskLevel(String riskLevel) { this.riskLevel = riskLevel; }

    public String getDecision() { return decision; }
    public void setDecision(String decision) { this.decision = decision; }

    public String getModelVersion() { return modelVersion; }
    public void setModelVersion(String modelVersion) { this.modelVersion = modelVersion; }

    public String getRawFactors() { return rawFactors; }
    public void setRawFactors(String rawFactors) { this.rawFactors = rawFactors; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}

