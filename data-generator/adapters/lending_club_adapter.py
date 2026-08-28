import datetime
from decimal import Decimal
from typing import Any, Dict, List, Set
from .base_adapter import BasePublicDatasetAdapter, DatasetBundle

class LendingClubAdapter(BasePublicDatasetAdapter):
    """
    Adapter for LendingClub OpenML P2P Loan Dataset.
    Translates real underwriting metrics, credit grades, income, and default/loss outcomes
    into Sentinel's relational schema and canonical Neo4j graph.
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

        # Grade-to-Dealer mapping
        grade_map = {
            "A": ("DLR-LC-01", "Tier 1 Prime Lending Channel", "LOW"),
            "B": ("DLR-LC-02", "Standard Commercial Partner", "LOW"),
            "C": ("DLR-LC-03", "Mid-Tier Retail Network", "MEDIUM"),
            "D": ("DLR-LC-04", "Alternative Credit Distribution", "MEDIUM"),
            "E": ("DLR-LC-05", "Subprime Auto Alliance", "HIGH"),
            "F": ("DLR-LC-06", "High-Yield Distress Agency", "HIGH"),
            "G": ("DLR-LC-07", "Deep Subprime Brokerage", "HIGH")
        }

        for grade, (dlr_id, dlr_name, risk) in grade_map.items():
            bundle.dealers.append({
                "dealer_id": dlr_id,
                "dealer_name": dlr_name,
                "dealer_code": f"DLR-GRADE-{grade}",
                "risk_tier": risk,
                "is_active": True,
                "created_at": datetime.timezone.utc and datetime.datetime.now(datetime.timezone.utc).isoformat()
            })
            seen_dealers.add(dlr_id)

        purpose_map = {
            "car": "Used-Car",
            "major_purchase": "Consumer Durable",
            "small_business": "Commercial Vehicle",
            "home_improvement": "Tractor",
            "debt_consolidation": "Personal",
            "credit_card": "Two-Wheeler"
        }

        fraud_ring_members_temp = []

        for row in records:
            raw_id = str(row.get("id") or row.get("member_id") or "1000")
            app_id = f"APP-LC-{raw_id}"
            member_id = str(row.get("member_id") or raw_id)
            cust_id = f"CUS-LC-{member_id}"

            status = str(row.get("loan_status") or "Current").strip()
            is_default = status in ["Charged Off", "Default", "Late (31-120 days)", "Does not meet the credit policy. Status:Charged Off"]

            # 1. Location
            zip_code = str(row.get("zip_code") or "560xx").replace("x", "0")
            state = str(row.get("addr_state") or "KA")
            loc_id = f"LOC-LC-{zip_code}"
            if loc_id not in seen_locations:
                seen_locations.add(loc_id)
                bundle.locations.append({
                    "location_id": loc_id,
                    "pincode": zip_code[:6].zfill(6),
                    "district": f"District-{state}",
                    "state": state,
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 2. Dealer based on Grade
            grade = str(row.get("grade") or "B").upper()
            dealer_info = grade_map.get(grade, grade_map["B"])
            dealer_id = dealer_info[0]

            # 3. Loan Type
            purpose = str(row.get("purpose") or "credit_card").lower()
            loan_type = purpose_map.get(purpose, "Two-Wheeler")

            # 4. Device (simulated device grouping by zip + grade)
            dev_seed = f"DEV-LC-{zip_code}-{grade}"
            dev_id = f"DEV-LC-{self.hash_str(dev_seed)[:12]}"
            if dev_id not in seen_devices:
                seen_devices.add(dev_id)
                bundle.devices.append({
                    "device_id": dev_id,
                    "device_fingerprint_hash": self.hash_str(dev_seed),
                    "device_model": f"P2P Client Portal ({grade})",
                    "os_version": "Web/Chrome",
                    "ip_address": f"192.168.{int(raw_id[-2:]) % 255}.10",
                    "is_rooted": False,
                    "is_emulator": False,
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 5. Mobile
            mob_num = f"+9197{int(raw_id[-8:]):08d}"
            mob_id = f"MOB-LC-{self.hash_str(mob_num)[:12]}"
            if mob_id not in seen_mobiles:
                seen_mobiles.add(mob_id)
                bundle.mobile_identifiers.append({
                    "mobile_id": mob_id,
                    "mobile_number": mob_num,
                    "sim_hash": self.hash_str(mob_num),
                    "telco_operator": "Airtel",
                    "is_prepaid": True,
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 6. Bank Account
            acc_num = f"AC-LC-{raw_id}"
            acc_id = f"ACC-LC-{self.hash_str(acc_num)[:12]}"
            if acc_id not in seen_accounts:
                seen_accounts.add(acc_id)
                bundle.bank_accounts.append({
                    "account_id": acc_id,
                    "account_number": acc_num,
                    "ifsc_code": "HDFC0001234",
                    "bank_name": "HDFC Bank",
                    "account_type": "SAVINGS",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 7. Customer
            if cust_id not in seen_customers:
                seen_customers.add(cust_id)
                annual_inc = float(row.get("annual_inc") or 60000.0)
                monthly_income = Decimal(str(round(max(15000.0, annual_inc / 12.0), 2)))
                bundle.customers.append({
                    "customer_id": cust_id,
                    "first_name": "Borrower",
                    "last_name": f"P2P-{raw_id[-4:]}",
                    "date_of_birth": "1988-11-20",
                    "gender": "M" if int(raw_id) % 2 == 0 else "F",
                    "pan_hash": self.hash_str(f"PAN-{cust_id}"),
                    "aadhaar_hash": self.hash_str(f"AADHAAR-{cust_id}"),
                    "monthly_income": monthly_income,
                    "employment_type": "SALARIED",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 8. Application
            loan_amnt = float(row.get("loan_amnt") or 10000.0)
            requested_amount = Decimal(str(round(loan_amnt * 85, 2)))
            term_str = str(row.get("term") or "36 months")
            tenure = 60 if "60" in term_str else 36

            bundle.applications.append({
                "application_id": app_id,
                "customer_id": cust_id,
                "dealer_id": dealer_id,
                "device_id": dev_id,
                "mobile_id": mob_id,
                "bank_account_id": acc_id,
                "location_id": loc_id,
                "loan_type": loan_type,
                "requested_amount": requested_amount,
                "tenure_months": tenure,
                "application_status": "DECLINED" if is_default else "APPROVED",
                "rejection_reason": "High credit risk / default history" if is_default else None,
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
            })

            # 9. Fraud Rings / High Default Clusters
            if is_default:
                ring_id = f"FR-LC-{dealer_id}"
                if ring_id not in seen_rings:
                    seen_rings.add(ring_id)
                    bundle.fraud_rings.append({
                        "ring_id": ring_id,
                        "ring_name": f"LendingClub Subprime Default Cluster ({grade})",
                        "pattern_type": "PATTERN_C_ROGUE_DEALER",
                        "detection_strategy": "PUBLIC_DATASET_IMPORT",
                        "estimated_exposure": Decimal("450000.00"),
                        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                    })
                fraud_ring_members_temp.append({
                    "member_id": f"FRM-LC-{raw_id}",
                    "ring_id": ring_id,
                    "entity_type": "APPLICATION",
                    "entity_id": app_id,
                    "role_in_ring": "DEFAULTED_APPLICANT",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

        bundle.fraud_ring_members = fraud_ring_members_temp
        return bundle
