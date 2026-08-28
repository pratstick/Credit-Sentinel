from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional, List, Dict, Any


@dataclass
class Location:
    location_id: str
    pincode: str
    city: str
    state: str
    latitude: float
    longitude: float
    created_at: datetime


@dataclass
class Dealer:
    dealer_id: str
    dealer_name: str
    dealer_code: str
    city: str
    state: str
    pincode: str
    status: str
    risk_tier: str
    created_at: datetime


@dataclass
class Customer:
    customer_id: str
    first_name: str
    last_name: str
    dob: date
    phone_hash: str
    email_hash: str
    national_id_hash: str
    monthly_income: float
    employment_type: str
    created_at: datetime
    updated_at: datetime


@dataclass
class Device:
    device_id: str
    device_fingerprint_hash: str
    device_model: str
    os_version: str
    ip_address_hash: str
    first_seen_at: datetime
    last_seen_at: datetime


@dataclass
class BankAccount:
    account_id: str
    account_number_hash: str
    ifsc_code: str
    bank_name: str
    account_type: str
    created_at: datetime


@dataclass
class MobileIdentifier:
    mobile_id: str
    phone_hash: str
    sim_operator: str
    first_seen_at: datetime
    last_seen_at: datetime


@dataclass
class Application:
    application_id: str
    customer_id: str
    dealer_id: str
    device_id: str
    mobile_id: str
    bank_account_id: str
    location_id: str
    guarantor_customer_id: Optional[str]
    loan_type: str
    requested_amount: float
    tenure_months: int
    application_status: str
    created_at: datetime
    updated_at: datetime


@dataclass
class Loan:
    loan_id: str
    application_id: str
    customer_id: str
    principal_amount: float
    interest_rate: float
    tenure_months: int
    disbursement_date: date
    status: str
    created_at: datetime
    updated_at: datetime


@dataclass
class Payment:
    payment_id: str
    loan_id: str
    amount: float
    due_date: date
    paid_date: Optional[date]
    payment_status: str
    created_at: datetime


@dataclass
class RiskDecision:
    decision_id: str
    application_id: str
    risk_score: int
    risk_level: str
    decision: str
    model_version: str
    raw_factors: Dict[str, Any]
    created_at: datetime


@dataclass
class Alert:
    alert_id: str
    alert_type: str
    severity: str
    entity_type: str
    entity_id: str
    status: str
    risk_score: int
    assigned_to: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime


@dataclass
class AuditLog:
    audit_id: str
    entity_type: str
    entity_id: str
    action: str
    actor: str
    metadata: Dict[str, Any]
    created_at: datetime


@dataclass
class FraudRing:
    ring_id: str
    ring_name: str
    pattern_type: str
    description: str
    estimated_exposure: float
    created_at: datetime


@dataclass
class FraudRingMember:
    ring_id: str
    entity_type: str
    entity_id: str
    role_description: str
    is_ground_truth: bool
    created_at: datetime


@dataclass
class Dataset:
    locations: List[Location] = field(default_factory=list)
    dealers: List[Dealer] = field(default_factory=list)
    customers: List[Customer] = field(default_factory=list)
    devices: List[Device] = field(default_factory=list)
    bank_accounts: List[BankAccount] = field(default_factory=list)
    mobile_identifiers: List[MobileIdentifier] = field(default_factory=list)
    applications: List[Application] = field(default_factory=list)
    loans: List[Loan] = field(default_factory=list)
    payments: List[Payment] = field(default_factory=list)
    risk_decisions: List[RiskDecision] = field(default_factory=list)
    alerts: List[Alert] = field(default_factory=list)
    audit_logs: List[AuditLog] = field(default_factory=list)
    fraud_rings: List[FraudRing] = field(default_factory=list)
    fraud_ring_members: List[FraudRingMember] = field(default_factory=list)

