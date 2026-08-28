package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.IdClass;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "fraud_ring_members")
@IdClass(FraudRingMemberId.class)
public class FraudRingMemberEntity {

    @Id
    @Column(name = "ring_id", length = 64, nullable = false)
    private String ringId;

    @Id
    @Column(name = "entity_type", length = 50, nullable = false)
    private String entityType;

    @Id
    @Column(name = "entity_id", length = 64, nullable = false)
    private String entityId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "ring_id", insertable = false, updatable = false)
    private FraudRingEntity fraudRing;

    @Column(name = "role_description", length = 100)
    private String roleDescription;

    @Column(name = "is_ground_truth", nullable = false)
    private Boolean isGroundTruth = true;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    public FraudRingMemberEntity() {}

    public FraudRingMemberEntity(String ringId, String entityType, String entityId, String roleDescription, Boolean isGroundTruth) {
        this.ringId = ringId;
        this.entityType = entityType;
        this.entityId = entityId;
        this.roleDescription = roleDescription;
        this.isGroundTruth = isGroundTruth != null ? isGroundTruth : true;
        this.createdAt = Instant.now();
    }

    public String getRingId() { return ringId; }
    public void setRingId(String ringId) { this.ringId = ringId; }

    public String getEntityType() { return entityType; }
    public void setEntityType(String entityType) { this.entityType = entityType; }

    public String getEntityId() { return entityId; }
    public void setEntityId(String entityId) { this.entityId = entityId; }

    public FraudRingEntity getFraudRing() { return fraudRing; }
    public void setFraudRing(FraudRingEntity fraudRing) { this.fraudRing = fraudRing; }

    public String getRoleDescription() { return roleDescription; }
    public void setRoleDescription(String roleDescription) { this.roleDescription = roleDescription; }

    public Boolean getIsGroundTruth() { return isGroundTruth; }
    public void setIsGroundTruth(Boolean isGroundTruth) { this.isGroundTruth = isGroundTruth; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}

