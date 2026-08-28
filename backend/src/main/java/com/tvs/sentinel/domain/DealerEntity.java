package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "dealers")
public class DealerEntity {

    @Id
    @Column(name = "dealer_id", length = 64, nullable = false)
    private String dealerId;

    @Column(name = "dealer_name", length = 150, nullable = false)
    private String dealerName;

    @Column(name = "dealer_code", length = 50, unique = true, nullable = false)
    private String dealerCode;

    @Column(name = "city", length = 100, nullable = false)
    private String city;

    @Column(name = "state", length = 100, nullable = false)
    private String state;

    @Column(name = "pincode", length = 20, nullable = false)
    private String pincode;

    @Column(name = "status", length = 50, nullable = false)
    private String status = "ACTIVE";

    @Column(name = "risk_tier", length = 50, nullable = false)
    private String riskTier = "LOW";

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    public DealerEntity() {}

    public DealerEntity(String dealerId, String dealerName, String dealerCode, String city, String state, String pincode, String status, String riskTier) {
        this.dealerId = dealerId;
        this.dealerName = dealerName;
        this.dealerCode = dealerCode;
        this.city = city;
        this.state = state;
        this.pincode = pincode;
        this.status = status != null ? status : "ACTIVE";
        this.riskTier = riskTier != null ? riskTier : "LOW";
        this.createdAt = Instant.now();
    }

    public String getDealerId() { return dealerId; }
    public void setDealerId(String dealerId) { this.dealerId = dealerId; }

    public String getDealerName() { return dealerName; }
    public void setDealerName(String dealerName) { this.dealerName = dealerName; }

    public String getDealerCode() { return dealerCode; }
    public void setDealerCode(String dealerCode) { this.dealerCode = dealerCode; }

    public String getCity() { return city; }
    public void setCity(String city) { this.city = city; }

    public String getState() { return state; }
    public void setState(String state) { this.state = state; }

    public String getPincode() { return pincode; }
    public void setPincode(String pincode) { this.pincode = pincode; }

    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }

    public String getRiskTier() { return riskTier; }
    public void setRiskTier(String riskTier) { this.riskTier = riskTier; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}

