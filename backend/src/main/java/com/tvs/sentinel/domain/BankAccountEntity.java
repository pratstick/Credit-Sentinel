package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

@Entity
@Table(name = "bank_accounts")
public class BankAccountEntity {

    @Id
    @Column(name = "account_id", length = 64, nullable = false)
    private String accountId;

    @Column(name = "account_number_hash", length = 64, unique = true, nullable = false)
    private String accountNumberHash;

    @Column(name = "ifsc_code", length = 20, nullable = false)
    private String ifscCode;

    @Column(name = "bank_name", length = 100, nullable = false)
    private String bankName;

    @Column(name = "account_type", length = 50, nullable = false)
    private String accountType = "SAVINGS";

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    public BankAccountEntity() {}

    public BankAccountEntity(String accountId, String accountNumberHash, String ifscCode, String bankName, String accountType) {
        this.accountId = accountId;
        this.accountNumberHash = accountNumberHash;
        this.ifscCode = ifscCode;
        this.bankName = bankName;
        this.accountType = accountType != null ? accountType : "SAVINGS";
        this.createdAt = Instant.now();
    }

    public String getAccountId() { return accountId; }
    public void setAccountId(String accountId) { this.accountId = accountId; }

    public String getAccountNumberHash() { return accountNumberHash; }
    public void setAccountNumberHash(String accountNumberHash) { this.accountNumberHash = accountNumberHash; }

    public String getIfscCode() { return ifscCode; }
    public void setIfscCode(String ifscCode) { this.ifscCode = ifscCode; }

    public String getBankName() { return bankName; }
    public void setBankName(String bankName) { this.bankName = bankName; }

    public String getAccountType() { return accountType; }
    public void setAccountType(String accountType) { this.accountType = accountType; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}

