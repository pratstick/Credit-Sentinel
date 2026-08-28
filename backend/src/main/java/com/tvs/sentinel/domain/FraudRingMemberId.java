package com.tvs.sentinel.domain;

import java.io.Serializable;
import java.util.Objects;

public class FraudRingMemberId implements Serializable {

    private String ringId;
    private String entityType;
    private String entityId;

    public FraudRingMemberId() {}

    public FraudRingMemberId(String ringId, String entityType, String entityId) {
        this.ringId = ringId;
        this.entityType = entityType;
        this.entityId = entityId;
    }

    public String getRingId() { return ringId; }
    public void setRingId(String ringId) { this.ringId = ringId; }

    public String getEntityType() { return entityType; }
    public void setEntityType(String entityType) { this.entityType = entityType; }

    public String getEntityId() { return entityId; }
    public void setEntityId(String entityId) { this.entityId = entityId; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof FraudRingMemberId that)) return false;
        return Objects.equals(ringId, that.ringId) &&
               Objects.equals(entityType, that.entityType) &&
               Objects.equals(entityId, that.entityId);
    }

    @Override
    public int hashCode() {
        return Objects.hash(ringId, entityType, entityId);
    }
}

