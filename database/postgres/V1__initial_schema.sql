-- TVS Credit Sentinel - Phase 2 Initial Relational Schema
-- Flyway Migration V1

-- 1. Locations
CREATE TABLE IF NOT EXISTS locations (
    location_id VARCHAR(64) PRIMARY KEY,
    pincode VARCHAR(20) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    latitude NUMERIC(10, 6),
    longitude NUMERIC(10, 6),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_locations_pincode ON locations(pincode);
CREATE INDEX IF NOT EXISTS idx_locations_city_state ON locations(city, state);

-- 2. Dealers
CREATE TABLE IF NOT EXISTS dealers (
    dealer_id VARCHAR(64) PRIMARY KEY,
    dealer_name VARCHAR(150) NOT NULL,
    dealer_code VARCHAR(50) UNIQUE NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(20) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    risk_tier VARCHAR(50) NOT NULL DEFAULT 'LOW',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dealers_code ON dealers(dealer_code);
CREATE INDEX IF NOT EXISTS idx_dealers_risk_tier ON dealers(risk_tier);
CREATE INDEX IF NOT EXISTS idx_dealers_pincode ON dealers(pincode);

-- 3. Customers
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    dob DATE NOT NULL,
    phone_hash VARCHAR(64) NOT NULL,
    email_hash VARCHAR(64),
    national_id_hash VARCHAR(64) NOT NULL,
    monthly_income NUMERIC(12, 2) NOT NULL,
    employment_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_customers_phone_hash ON customers(phone_hash);
CREATE INDEX IF NOT EXISTS idx_customers_national_id_hash ON customers(national_id_hash);
CREATE INDEX IF NOT EXISTS idx_customers_created_at ON customers(created_at);

-- 4. Devices
CREATE TABLE IF NOT EXISTS devices (
    device_id VARCHAR(64) PRIMARY KEY,
    device_fingerprint_hash VARCHAR(64) UNIQUE NOT NULL,
    device_model VARCHAR(100),
    os_version VARCHAR(100),
    ip_address_hash VARCHAR(64),
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_devices_fingerprint ON devices(device_fingerprint_hash);
CREATE INDEX IF NOT EXISTS idx_devices_ip_hash ON devices(ip_address_hash);

-- 5. Bank Accounts
CREATE TABLE IF NOT EXISTS bank_accounts (
    account_id VARCHAR(64) PRIMARY KEY,
    account_number_hash VARCHAR(64) UNIQUE NOT NULL,
    ifsc_code VARCHAR(20) NOT NULL,
    bank_name VARCHAR(100) NOT NULL,
    account_type VARCHAR(50) NOT NULL DEFAULT 'SAVINGS',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_bank_accounts_number_hash ON bank_accounts(account_number_hash);
CREATE INDEX IF NOT EXISTS idx_bank_accounts_ifsc ON bank_accounts(ifsc_code);

-- 6. Mobile Identifiers
CREATE TABLE IF NOT EXISTS mobile_identifiers (
    mobile_id VARCHAR(64) PRIMARY KEY,
    phone_hash VARCHAR(64) UNIQUE NOT NULL,
    sim_operator VARCHAR(50),
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_mobiles_phone_hash ON mobile_identifiers(phone_hash);

-- 7. Applications
CREATE TABLE IF NOT EXISTS applications (
    application_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL REFERENCES customers(customer_id),
    dealer_id VARCHAR(64) NOT NULL REFERENCES dealers(dealer_id),
    device_id VARCHAR(64) NOT NULL REFERENCES devices(device_id),
    mobile_id VARCHAR(64) NOT NULL REFERENCES mobile_identifiers(mobile_id),
    bank_account_id VARCHAR(64) NOT NULL REFERENCES bank_accounts(account_id),
    location_id VARCHAR(64) NOT NULL REFERENCES locations(location_id),
    guarantor_customer_id VARCHAR(64) REFERENCES customers(customer_id),
    loan_type VARCHAR(50) NOT NULL,
    requested_amount NUMERIC(12, 2) NOT NULL,
    tenure_months INT NOT NULL,
    application_status VARCHAR(50) NOT NULL DEFAULT 'SUBMITTED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_applications_customer ON applications(customer_id);
CREATE INDEX IF NOT EXISTS idx_applications_dealer ON applications(dealer_id);
CREATE INDEX IF NOT EXISTS idx_applications_device ON applications(device_id);
CREATE INDEX IF NOT EXISTS idx_applications_mobile ON applications(mobile_id);
CREATE INDEX IF NOT EXISTS idx_applications_bank ON applications(bank_account_id);
CREATE INDEX IF NOT EXISTS idx_applications_location ON applications(location_id);
CREATE INDEX IF NOT EXISTS idx_applications_guarantor ON applications(guarantor_customer_id);
CREATE INDEX IF NOT EXISTS idx_applications_status ON applications(application_status);
CREATE INDEX IF NOT EXISTS idx_applications_created_at ON applications(created_at);

-- 8. Loans
CREATE TABLE IF NOT EXISTS loans (
    loan_id VARCHAR(64) PRIMARY KEY,
    application_id VARCHAR(64) UNIQUE NOT NULL REFERENCES applications(application_id),
    customer_id VARCHAR(64) NOT NULL REFERENCES customers(customer_id),
    principal_amount NUMERIC(12, 2) NOT NULL,
    interest_rate NUMERIC(5, 2) NOT NULL,
    tenure_months INT NOT NULL,
    disbursement_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_loans_customer ON loans(customer_id);
CREATE INDEX IF NOT EXISTS idx_loans_status ON loans(status);

-- 9. Payments
CREATE TABLE IF NOT EXISTS payments (
    payment_id VARCHAR(64) PRIMARY KEY,
    loan_id VARCHAR(64) NOT NULL REFERENCES loans(loan_id),
    amount NUMERIC(12, 2) NOT NULL,
    due_date DATE NOT NULL,
    paid_date DATE,
    payment_status VARCHAR(50) NOT NULL DEFAULT 'PAID',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payments_loan ON payments(loan_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(payment_status);
CREATE INDEX IF NOT EXISTS idx_payments_due_date ON payments(due_date);

-- 10. Risk Decisions
CREATE TABLE IF NOT EXISTS risk_decisions (
    decision_id VARCHAR(64) PRIMARY KEY,
    application_id VARCHAR(64) NOT NULL REFERENCES applications(application_id),
    risk_score INT NOT NULL,
    risk_level VARCHAR(50) NOT NULL,
    decision VARCHAR(50) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    raw_factors JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_risk_decisions_app ON risk_decisions(application_id);
CREATE INDEX IF NOT EXISTS idx_risk_decisions_level ON risk_decisions(risk_level);
CREATE INDEX IF NOT EXISTS idx_risk_decisions_decision ON risk_decisions(decision);
CREATE INDEX IF NOT EXISTS idx_risk_decisions_created_at ON risk_decisions(created_at);

-- 11. Alerts
CREATE TABLE IF NOT EXISTS alerts (
    alert_id VARCHAR(64) PRIMARY KEY,
    alert_type VARCHAR(100) NOT NULL,
    severity VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(64) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'OPEN',
    risk_score INT NOT NULL,
    assigned_to VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status);
CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity);
CREATE INDEX IF NOT EXISTS idx_alerts_entity ON alerts(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at);

-- 12. Audit Logs
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id VARCHAR(64) PRIMARY KEY,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(64) NOT NULL,
    action VARCHAR(100) NOT NULL,
    actor VARCHAR(100) NOT NULL,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- 13. Fraud Rings (Ground Truth Registry)
CREATE TABLE IF NOT EXISTS fraud_rings (
    ring_id VARCHAR(64) PRIMARY KEY,
    ring_name VARCHAR(150) NOT NULL,
    pattern_type VARCHAR(50) NOT NULL,
    description TEXT,
    estimated_exposure NUMERIC(14, 2) DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_fraud_rings_pattern ON fraud_rings(pattern_type);

-- 14. Fraud Ring Members (Ground Truth Entity Links)
CREATE TABLE IF NOT EXISTS fraud_ring_members (
    ring_id VARCHAR(64) NOT NULL REFERENCES fraud_rings(ring_id) ON DELETE CASCADE,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(64) NOT NULL,
    role_description VARCHAR(100),
    is_ground_truth BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (ring_id, entity_type, entity_id)
);

CREATE INDEX IF NOT EXISTS idx_fraud_ring_members_entity ON fraud_ring_members(entity_type, entity_id);

