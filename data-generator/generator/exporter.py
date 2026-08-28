import csv
import json
import os
from datetime import date, datetime
from typing import Any, Dict, List

from .models import Dataset


def _sql_val(val: Any) -> str:
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, (date, datetime)):
        return f"'{val.isoformat()}'"
    if isinstance(val, dict):
        escaped_json = json.dumps(val).replace("'", "''")
        return f"'{escaped_json}'::jsonb"
    escaped = str(val).replace("'", "''")
    return f"'{escaped}'"


class DatasetExporter:
    """Exports Dataset into SQL scripts, CSV files, JSON payloads, or direct DB writes."""

    def __init__(self, dataset: Dataset):
        self.dataset = dataset

    def generate_sql(self) -> str:
        """Generates idempotent SQL INSERT statements."""
        lines: List[str] = [
            "-- TVS Credit Sentinel - Seed Data",
            "-- Generated deterministically",
            "BEGIN;\n"
        ]

        # Locations
        if self.dataset.locations:
            lines.append("-- Locations")
            for loc in self.dataset.locations:
                lines.append(
                    f"INSERT INTO locations (location_id, pincode, city, state, latitude, longitude, created_at) "
                    f"VALUES ({_sql_val(loc.location_id)}, {_sql_val(loc.pincode)}, {_sql_val(loc.city)}, {_sql_val(loc.state)}, "
                    f"{_sql_val(loc.latitude)}, {_sql_val(loc.longitude)}, {_sql_val(loc.created_at)}) "
                    f"ON CONFLICT (location_id) DO NOTHING;"
                )
            lines.append("")

        # Dealers
        if self.dataset.dealers:
            lines.append("-- Dealers")
            for d in self.dataset.dealers:
                lines.append(
                    f"INSERT INTO dealers (dealer_id, dealer_name, dealer_code, city, state, pincode, status, risk_tier, created_at) "
                    f"VALUES ({_sql_val(d.dealer_id)}, {_sql_val(d.dealer_name)}, {_sql_val(d.dealer_code)}, {_sql_val(d.city)}, "
                    f"{_sql_val(d.state)}, {_sql_val(d.pincode)}, {_sql_val(d.status)}, {_sql_val(d.risk_tier)}, {_sql_val(d.created_at)}) "
                    f"ON CONFLICT (dealer_id) DO NOTHING;"
                )
            lines.append("")

        # Customers
        if self.dataset.customers:
            lines.append("-- Customers")
            for c in self.dataset.customers:
                lines.append(
                    f"INSERT INTO customers (customer_id, first_name, last_name, dob, phone_hash, email_hash, national_id_hash, monthly_income, employment_type, created_at, updated_at) "
                    f"VALUES ({_sql_val(c.customer_id)}, {_sql_val(c.first_name)}, {_sql_val(c.last_name)}, {_sql_val(c.dob)}, "
                    f"{_sql_val(c.phone_hash)}, {_sql_val(c.email_hash)}, {_sql_val(c.national_id_hash)}, {_sql_val(c.monthly_income)}, "
                    f"{_sql_val(c.employment_type)}, {_sql_val(c.created_at)}, {_sql_val(c.updated_at)}) "
                    f"ON CONFLICT (customer_id) DO NOTHING;"
                )
            lines.append("")

        # Devices
        if self.dataset.devices:
            lines.append("-- Devices")
            for dev in self.dataset.devices:
                lines.append(
                    f"INSERT INTO devices (device_id, device_fingerprint_hash, device_model, os_version, ip_address_hash, first_seen_at, last_seen_at) "
                    f"VALUES ({_sql_val(dev.device_id)}, {_sql_val(dev.device_fingerprint_hash)}, {_sql_val(dev.device_model)}, "
                    f"{_sql_val(dev.os_version)}, {_sql_val(dev.ip_address_hash)}, {_sql_val(dev.first_seen_at)}, {_sql_val(dev.last_seen_at)}) "
                    f"ON CONFLICT (device_id) DO NOTHING;"
                )
            lines.append("")

        # Mobile Identifiers
        if self.dataset.mobile_identifiers:
            lines.append("-- Mobile Identifiers")
            for m in self.dataset.mobile_identifiers:
                lines.append(
                    f"INSERT INTO mobile_identifiers (mobile_id, phone_hash, sim_operator, first_seen_at, last_seen_at) "
                    f"VALUES ({_sql_val(m.mobile_id)}, {_sql_val(m.phone_hash)}, {_sql_val(m.sim_operator)}, "
                    f"{_sql_val(m.first_seen_at)}, {_sql_val(m.last_seen_at)}) "
                    f"ON CONFLICT (mobile_id) DO NOTHING;"
                )
            lines.append("")

        # Bank Accounts
        if self.dataset.bank_accounts:
            lines.append("-- Bank Accounts")
            for b in self.dataset.bank_accounts:
                lines.append(
                    f"INSERT INTO bank_accounts (account_id, account_number_hash, ifsc_code, bank_name, account_type, created_at) "
                    f"VALUES ({_sql_val(b.account_id)}, {_sql_val(b.account_number_hash)}, {_sql_val(b.ifsc_code)}, "
                    f"{_sql_val(b.bank_name)}, {_sql_val(b.account_type)}, {_sql_val(b.created_at)}) "
                    f"ON CONFLICT (account_id) DO NOTHING;"
                )
            lines.append("")

        # Applications
        if self.dataset.applications:
            lines.append("-- Applications")
            for a in self.dataset.applications:
                lines.append(
                    f"INSERT INTO applications (application_id, customer_id, dealer_id, device_id, mobile_id, bank_account_id, location_id, guarantor_customer_id, loan_type, requested_amount, tenure_months, application_status, created_at, updated_at) "
                    f"VALUES ({_sql_val(a.application_id)}, {_sql_val(a.customer_id)}, {_sql_val(a.dealer_id)}, {_sql_val(a.device_id)}, "
                    f"{_sql_val(a.mobile_id)}, {_sql_val(a.bank_account_id)}, {_sql_val(a.location_id)}, {_sql_val(a.guarantor_customer_id)}, "
                    f"{_sql_val(a.loan_type)}, {_sql_val(a.requested_amount)}, {_sql_val(a.tenure_months)}, {_sql_val(a.application_status)}, "
                    f"{_sql_val(a.created_at)}, {_sql_val(a.updated_at)}) "
                    f"ON CONFLICT (application_id) DO NOTHING;"
                )
            lines.append("")

        # Loans
        if self.dataset.loans:
            lines.append("-- Loans")
            for l in self.dataset.loans:
                lines.append(
                    f"INSERT INTO loans (loan_id, application_id, customer_id, principal_amount, interest_rate, tenure_months, disbursement_date, status, created_at, updated_at) "
                    f"VALUES ({_sql_val(l.loan_id)}, {_sql_val(l.application_id)}, {_sql_val(l.customer_id)}, {_sql_val(l.principal_amount)}, "
                    f"{_sql_val(l.interest_rate)}, {_sql_val(l.tenure_months)}, {_sql_val(l.disbursement_date)}, {_sql_val(l.status)}, "
                    f"{_sql_val(l.created_at)}, {_sql_val(l.updated_at)}) "
                    f"ON CONFLICT (loan_id) DO NOTHING;"
                )
            lines.append("")

        # Payments
        if self.dataset.payments:
            lines.append("-- Payments")
            for p in self.dataset.payments:
                lines.append(
                    f"INSERT INTO payments (payment_id, loan_id, amount, due_date, paid_date, payment_status, created_at) "
                    f"VALUES ({_sql_val(p.payment_id)}, {_sql_val(p.loan_id)}, {_sql_val(p.amount)}, {_sql_val(p.due_date)}, "
                    f"{_sql_val(p.paid_date)}, {_sql_val(p.payment_status)}, {_sql_val(p.created_at)}) "
                    f"ON CONFLICT (payment_id) DO NOTHING;"
                )
            lines.append("")

        # Fraud Rings (Ground Truth)
        if self.dataset.fraud_rings:
            lines.append("-- Fraud Rings (Ground Truth Registry)")
            for fr in self.dataset.fraud_rings:
                lines.append(
                    f"INSERT INTO fraud_rings (ring_id, ring_name, pattern_type, description, estimated_exposure, created_at) "
                    f"VALUES ({_sql_val(fr.ring_id)}, {_sql_val(fr.ring_name)}, {_sql_val(fr.pattern_type)}, "
                    f"{_sql_val(fr.description)}, {_sql_val(fr.estimated_exposure)}, {_sql_val(fr.created_at)}) "
                    f"ON CONFLICT (ring_id) DO NOTHING;"
                )
            lines.append("")

        # Fraud Ring Members (Ground Truth)
        if self.dataset.fraud_ring_members:
            lines.append("-- Fraud Ring Members (Ground Truth Links)")
            for frm in self.dataset.fraud_ring_members:
                lines.append(
                    f"INSERT INTO fraud_ring_members (ring_id, entity_type, entity_id, role_description, is_ground_truth, created_at) "
                    f"VALUES ({_sql_val(frm.ring_id)}, {_sql_val(frm.entity_type)}, {_sql_val(frm.entity_id)}, "
                    f"{_sql_val(frm.role_description)}, {_sql_val(frm.is_ground_truth)}, {_sql_val(frm.created_at)}) "
                    f"ON CONFLICT (ring_id, entity_type, entity_id) DO NOTHING;"
                )
            lines.append("")

        lines.append("COMMIT;\n")
        return "\n".join(lines)

    def export_csv(self, output_dir: str) -> Dict[str, str]:
        """Exports each entity set into individual CSV files."""
        os.makedirs(output_dir, exist_ok=True)
        file_map = {}

        # Tables to export
        exports = [
            ("locations.csv", self.dataset.locations),
            ("dealers.csv", self.dataset.dealers),
            ("customers.csv", self.dataset.customers),
            ("devices.csv", self.dataset.devices),
            ("mobile_identifiers.csv", self.dataset.mobile_identifiers),
            ("bank_accounts.csv", self.dataset.bank_accounts),
            ("applications.csv", self.dataset.applications),
            ("loans.csv", self.dataset.loans),
            ("payments.csv", self.dataset.payments),
            ("fraud_rings.csv", self.dataset.fraud_rings),
            ("fraud_ring_members.csv", self.dataset.fraud_ring_members),
        ]

        for fname, items in exports:
            if not items:
                continue
            path = os.path.join(output_dir, fname)
            fields = list(items[0].__dict__.keys())
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for item in items:
                    row = {}
                    for k, v in item.__dict__.items():
                        if isinstance(v, (date, datetime)):
                            row[k] = v.isoformat()
                        elif isinstance(v, dict):
                            row[k] = json.dumps(v)
                        else:
                            row[k] = v
                    writer.writerow(row)
            file_map[fname] = path

        return file_map

    def export_json(self, output_file: str) -> None:
        """Exports complete dataset to JSON."""
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)

        def _json_serial(obj: Any) -> Any:
            if isinstance(obj, (date, datetime)):
                return obj.isoformat()
            if hasattr(obj, "__dict__"):
                return obj.__dict__
            raise TypeError(f"Type {type(obj)} not serializable")

        data = {
            "locations": [l.__dict__ for l in self.dataset.locations],
            "dealers": [d.__dict__ for d in self.dataset.dealers],
            "customers": [c.__dict__ for c in self.dataset.customers],
            "devices": [dev.__dict__ for dev in self.dataset.devices],
            "mobile_identifiers": [m.__dict__ for m in self.dataset.mobile_identifiers],
            "bank_accounts": [b.__dict__ for b in self.dataset.bank_accounts],
            "applications": [a.__dict__ for a in self.dataset.applications],
            "loans": [l.__dict__ for l in self.dataset.loans],
            "payments": [p.__dict__ for p in self.dataset.payments],
            "fraud_rings": [fr.__dict__ for fr in self.dataset.fraud_rings],
            "fraud_ring_members": [frm.__dict__ for frm in self.dataset.fraud_ring_members],
        }

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, default=_json_serial, indent=2)

