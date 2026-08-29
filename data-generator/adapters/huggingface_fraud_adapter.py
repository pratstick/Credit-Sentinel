import datetime
from decimal import Decimal
from typing import Any, Dict, List, Set
from .base_adapter import BasePublicDatasetAdapter, DatasetBundle

class HuggingFaceFraudAdapter(BasePublicDatasetAdapter):
    """
    Adapter for Hugging Face Financial Fraud Benchmark (Cifer/PaySim Benchmark).
    Translates real financial transaction graphs, originators, beneficiaries, and ground-truth
    fraud clusters into Sentinel's relational schema and canonical Neo4j knowledge graph.
    """

    def transform(self, records: List[Dict[str, Any]]) -> DatasetBundle:
        bundle = DatasetBundle()

        seen_locations: Set[str] = set()
        seen_dealers: Set[str] = set()
        seen_devices: Set[str] = set()
        seen_mobiles: Set[str] = set()
        seen_accounts: Set[str] = set()
        seen_customers: Set[str] = set()
        seen_rings: Set[str] = set()

        loan_type_map = {
            "TRANSFER": "TWO_WHEELER",
            "CASH_OUT": "CONSUMER_DURABLE",
            "PAYMENT": "USED_CAR",
            "DEBIT": "PERSONAL_LOAN",
            "CASH_IN": "TRACTOR"
        }

        fraud_ring_members_temp = []
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

        for idx, row in enumerate(records):
            orig = str(row.get("nameOrig") or f"orig_{idx}")
            dest = str(row.get("nameDest") or f"dest_{idx}")
            tx_type = str(row.get("type") or "TRANSFER").upper()
            is_fraud = int(row.get("isFraud", 0)) == 1 or int(row.get("isFlaggedFraud", 0)) == 1
            
            raw_amt = float(row.get("amount") or 1200.0)
            loan_amount = Decimal(str(round(max(25000.0, min(750000.0, raw_amt * 2.5)), 2)))
            
            orig_hash = self.hash_str(orig)[:10]
            dest_hash = self.hash_str(dest)[:10]
            app_id = f"APP-HF-{idx+1:05d}"
            cust_id = f"CUS-HF-{orig_hash}"
            acc_id = f"ACC-HF-{dest_hash}"
            dev_id = f"DEV-HF-{orig_hash[:6]}"
            mob_id = f"MOB-HF-{orig_hash}"
            loc_id = f"LOC-HF-{int(row.get('step', 1)) % 25:02d}"
            dealer_id = f"DLR-HF-{dest_hash[:4]}"

            # 1. Location
            if loc_id not in seen_locations:
                seen_locations.add(loc_id)
                pincode = f"600{int(row.get('step', 1)) % 90 + 10:03d}"
                bundle.locations.append({
                    "location_id": loc_id,
                    "pincode": pincode,
                    "city": "Chennai",
                    "state": "Tamil Nadu",
                    "latitude": Decimal("13.0827"),
                    "longitude": Decimal("80.2707"),
                    "created_at": now_iso
                })

            # 2. Dealer
            if dealer_id not in seen_dealers:
                seen_dealers.add(dealer_id)
                bundle.dealers.append({
                    "dealer_id": dealer_id,
                    "dealer_name": f"Partner Enterprise Hub {dealer_id[-4:]}",
                    "dealer_code": f"DLR-CODE-{dealer_id[-4:]}",
                    "city": "Chennai",
                    "state": "Tamil Nadu",
                    "pincode": "600002",
                    "status": "ACTIVE",
                    "risk_tier": "HIGH" if is_fraud else "LOW",
                    "created_at": now_iso
                })

            # 3. Device
            if dev_id not in seen_devices:
                seen_devices.add(dev_id)
                bundle.devices.append({
                    "device_id": dev_id,
                    "device_fingerprint_hash": self.hash_str(dev_id),
                    "device_model": f"Mobile Client Terminal ({dev_id[-4:]})",
                    "os_version": "Android 14",
                    "ip_address_hash": self.hash_str(f"10.50.{idx % 255}.12"),
                    "first_seen_at": now_iso,
                    "last_seen_at": now_iso
                })

            # 4. Mobile
            if mob_id not in seen_mobiles:
                seen_mobiles.add(mob_id)
                bundle.mobile_identifiers.append({
                    "mobile_id": mob_id,
                    "phone_hash": self.hash_str(f"+9198{idx:08d}"),
                    "sim_operator": "Airtel" if idx % 2 == 0 else "Jio",
                    "first_seen_at": now_iso,
                    "last_seen_at": now_iso
                })

            # 5. Bank Account
            if acc_id not in seen_accounts:
                seen_accounts.add(acc_id)
                bundle.bank_accounts.append({
                    "account_id": acc_id,
                    "account_number_hash": self.hash_str(acc_id),
                    "ifsc_code": "HDFC0001234",
                    "bank_name": "HDFC Bank",
                    "account_type": "SAVINGS",
                    "created_at": now_iso
                })

            # 6. Customer
            if cust_id not in seen_customers:
                seen_customers.add(cust_id)
                bundle.customers.append({
                    "customer_id": cust_id,
                    "first_name": "Applicant",
                    "last_name": f"HF-{orig[-4:]}",
                    "dob": "1991-07-14",
                    "phone_hash": self.hash_str(f"+9198{idx:08d}"),
                    "email_hash": self.hash_str(f"{orig}@example.com"),
                    "national_id_hash": self.hash_str(f"AADHAAR-{cust_id}"),
                    "monthly_income": Decimal("52000.00"),
                    "employment_type": "SALARIED",
                    "created_at": now_iso,
                    "updated_at": now_iso
                })

            # 7. Application
            bundle.applications.append({
                "application_id": app_id,
                "customer_id": cust_id,
                "dealer_id": dealer_id,
                "device_id": dev_id,
                "mobile_id": mob_id,
                "bank_account_id": acc_id,
                "location_id": loc_id,
                "guarantor_customer_id": None,
                "loan_type": loan_type_map.get(tx_type, "TWO_WHEELER"),
                "requested_amount": loan_amount,
                "tenure_months": 24,
                "application_status": "DECLINED" if is_fraud else "APPROVED",
                "created_at": now_iso,
                "updated_at": now_iso
            })

            # 8. Fraud Rings
            if is_fraud:
                ring_id = f"FR-HF-{dest_hash[:6]}"
                if ring_id not in seen_rings:
                    seen_rings.add(ring_id)
                    bundle.fraud_rings.append({
                        "ring_id": ring_id,
                        "ring_name": f"HuggingFace Mule Account Cluster ({dest_hash[:6]})",
                        "pattern_type": "SHARED_ACCOUNT",
                        "description": "Cross-origin financial transfer cluster funneling into common mule destination account.",
                        "estimated_exposure": Decimal("500000.00"),
                        "created_at": now_iso
                    })

                fraud_ring_members_temp.append({
                    "ring_id": ring_id,
                    "entity_type": "APPLICATION",
                    "entity_id": app_id,
                    "role_description": "Mule transaction participant",
                    "is_ground_truth": True,
                    "created_at": now_iso
                })

        bundle.fraud_ring_members = fraud_ring_members_temp
        return bundle
