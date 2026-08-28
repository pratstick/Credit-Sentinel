package com.tvs.sentinel.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

@Entity
@Table(name = "customers")
public class CustomerEntity {

    @Id
    @Column(name = "customer_id", length = 64, nullable = false)
    private String customerId;

    @Column(name = "first_name", length = 100, nullable = false)
    private String firstName;

    @Column(name = "last_name", length = 100, nullable = false)
    private String lastName;

    @Column(name = "dob", nullable = false)
    private LocalDate dob;

    @Column(name = "phone_hash", length = 64, nullable = false)
    private String phoneHash;

    @Column(name = "email_hash", length = 64)
    private String emailHash;

    @Column(name = "national_id_hash", length = 64, nullable = false)
    private String nationalIdHash;

    @Column(name = "monthly_income", precision = 12, scale = 2, nullable = false)
    private BigDecimal monthlyIncome;

    @Column(name = "employment_type", length = 50, nullable = false)
    private String employmentType;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt = Instant.now();

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt = Instant.now();

    public CustomerEntity() {}

    public CustomerEntity(String customerId, String firstName, String lastName, LocalDate dob,
                          String phoneHash, String emailHash, String nationalIdHash,
                          BigDecimal monthlyIncome, String employmentType) {
        this.customerId = customerId;
        this.firstName = firstName;
        this.lastName = lastName;
        this.dob = dob;
        this.phoneHash = phoneHash;
        this.emailHash = emailHash;
        this.nationalIdHash = nationalIdHash;
        this.monthlyIncome = monthlyIncome;
        this.employmentType = employmentType;
        this.createdAt = Instant.now();
        this.updatedAt = Instant.now();
    }

    public String getCustomerId() { return customerId; }
    public void setCustomerId(String customerId) { this.customerId = customerId; }

    public String getFirstName() { return firstName; }
    public void setFirstName(String firstName) { this.firstName = firstName; }

    public String getLastName() { return lastName; }
    public void setLastName(String lastName) { this.lastName = lastName; }

    public LocalDate getDob() { return dob; }
    public void setDob(LocalDate dob) { this.dob = dob; }

    public String getPhoneHash() { return phoneHash; }
    public void setPhoneHash(String phoneHash) { this.phoneHash = phoneHash; }

    public String getEmailHash() { return emailHash; }
    public void setEmailHash(String emailHash) { this.emailHash = emailHash; }

    public String getNationalIdHash() { return nationalIdHash; }
    public void setNationalIdHash(String nationalIdHash) { this.nationalIdHash = nationalIdHash; }

    public BigDecimal getMonthlyIncome() { return monthlyIncome; }
    public void setMonthlyIncome(BigDecimal monthlyIncome) { this.monthlyIncome = monthlyIncome; }

    public String getEmploymentType() { return employmentType; }
    public void setEmploymentType(String employmentType) { this.employmentType = employmentType; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }

    public Instant getUpdatedAt() { return updatedAt; }
    public void setUpdatedAt(Instant updatedAt) { this.updatedAt = updatedAt; }
}

