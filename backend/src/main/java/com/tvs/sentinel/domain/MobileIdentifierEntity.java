package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "mobile_identifiers")
public class MobileIdentifierEntity {

    @Id
    @Column(name = "mobile_id", length = 64, nullable = false)
    private String mobileId;

    @Column(name = "phone_hash", length = 64, unique = true, nullable = false)
    private String phoneHash;

    @Column(name = "sim_operator", length = 50)
    private String simOperator;

    @Column(name = "first_seen_at", nullable = false)
    private Instant firstSeenAt = Instant.now();

    @Column(name = "last_seen_at", nullable = false)
    private Instant lastSeenAt = Instant.now();

    public MobileIdentifierEntity() {}

    public MobileIdentifierEntity(String mobileId, String phoneHash, String simOperator) {
        this.mobileId = mobileId;
        this.phoneHash = phoneHash;
        this.simOperator = simOperator;
        this.firstSeenAt = Instant.now();
        this.lastSeenAt = Instant.now();
    }

    public String getMobileId() { return mobileId; }
    public void setMobileId(String mobileId) { this.mobileId = mobileId; }

    public String getPhoneHash() { return phoneHash; }
    public void setPhoneHash(String phoneHash) { this.phoneHash = phoneHash; }

    public String getSimOperator() { return simOperator; }
    public void setSimOperator(String simOperator) { this.simOperator = simOperator; }

    public Instant getFirstSeenAt() { return firstSeenAt; }
    public void setFirstSeenAt(Instant firstSeenAt) { this.firstSeenAt = firstSeenAt; }

    public Instant getLastSeenAt() { return lastSeenAt; }
    public void setLastSeenAt(Instant lastSeenAt) { this.lastSeenAt = lastSeenAt; }
}

