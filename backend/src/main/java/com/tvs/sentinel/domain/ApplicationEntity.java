package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "applications")
public class ApplicationEntity {

    @Id
    @Column(name = "application_id", length = 64, nullable = false)
    private String applicationId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "customer_id", nullable = false)
    private CustomerEntity customer;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "dealer_id", nullable = false)
    private DealerEntity dealer;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "device_id", nullable = false)
    private DeviceEntity device;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "mobile_id", nullable = false)
    private MobileIdentifierEntity mobile;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "bank_account_id", nullable = false)
    private BankAccountEntity bankAccount;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "location_id", nullable = false)
    private LocationEntity location;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "guarantor_customer_id")
    private CustomerEntity guarantorCustomer;

    @Column(name = "loan_type", length = 50, nullable = false)
    private String loanType;

    @Column(name = "requested_amount", precision = 12, scale = 2, nullable = false)
    private BigDecimal requestedAmount;

    @Column(name = "tenure_months", nullable = false)
    private Integer tenureMonths;

    @Column(name = "application_status", length = 50, nullable = false)
    private String applicationStatus = "SUBMITTED";

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt = Instant.now();

    public ApplicationEntity() {}

    public ApplicationEntity(String applicationId, CustomerEntity customer, DealerEntity dealer,
                             DeviceEntity device, MobileIdentifierEntity mobile,
                             BankAccountEntity bankAccount, LocationEntity location,
                             CustomerEntity guarantorCustomer, String loanType,
                             BigDecimal requestedAmount, Integer tenureMonths,
                             String applicationStatus) {
        this.applicationId = applicationId;
        this.customer = customer;
        this.dealer = dealer;
        this.device = device;
        this.mobile = mobile;
        this.bankAccount = bankAccount;
        this.location = location;
        this.guarantorCustomer = guarantorCustomer;
        this.loanType = loanType;
        this.requestedAmount = requestedAmount;
        this.tenureMonths = tenureMonths;
        this.applicationStatus = applicationStatus != null ? applicationStatus : "SUBMITTED";
        this.createdAt = Instant.now();
        this.updatedAt = Instant.now();
    }

    public String getApplicationId() { return applicationId; }
    public void setApplicationId(String applicationId) { this.applicationId = applicationId; }

    public CustomerEntity getCustomer() { return customer; }
    public void setCustomer(CustomerEntity customer) { this.customer = customer; }

    public DealerEntity getDealer() { return dealer; }
    public void setDealer(DealerEntity dealer) { this.dealer = dealer; }

    public DeviceEntity getDevice() { return device; }
    public void setDevice(DeviceEntity device) { this.device = device; }

    public MobileIdentifierEntity getMobile() { return mobile; }
    public void setMobile(MobileIdentifierEntity mobile) { this.mobile = mobile; }

    public BankAccountEntity getBankAccount() { return bankAccount; }
    public void setBankAccount(BankAccountEntity bankAccount) { this.bankAccount = bankAccount; }

    public LocationEntity getLocation() { return location; }
    public void setLocation(LocationEntity location) { this.location = location; }

    public CustomerEntity getGuarantorCustomer() { return guarantorCustomer; }
    public void setGuarantorCustomer(CustomerEntity guarantorCustomer) { this.guarantorCustomer = guarantorCustomer; }

    public String getLoanType() { return loanType; }
    public void setLoanType(String loanType) { this.loanType = loanType; }

    public BigDecimal getRequestedAmount() { return requestedAmount; }
    public void setRequestedAmount(BigDecimal requestedAmount) { this.requestedAmount = requestedAmount; }

    public Integer getTenureMonths() { return tenureMonths; }
    public void setTenureMonths(Integer tenureMonths) { this.tenureMonths = tenureMonths; }

    public String getApplicationStatus() { return applicationStatus; }
    public void setApplicationStatus(String applicationStatus) { this.applicationStatus = applicationStatus; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }

    public Instant getUpdatedAt() { return updatedAt; }
    public void setUpdatedAt(Instant updatedAt) { this.updatedAt = updatedAt; }
}

