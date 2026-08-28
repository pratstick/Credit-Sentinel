import datetime
from decimal import Decimal
from typing import Any, Dict, List, Set
from .base_adapter import BasePublicDatasetAdapter, DatasetBundle

class IeeeCisAdapter(BasePublicDatasetAdapter):
    """
    Adapter for IEEE-CIS / Vesta Fraud Detection Benchmark.
    Translates heterogeneous transaction, identity, device, and card records
    into Sentinel's relational schema and canonical Neo4j knowledge graph.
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

        # Pre-seed standard locations and dealers if not present
        product_map = {
            "W": ("DLR-IEEE-01", "Prime Auto Hub", "Two-Wheeler", "LOW"),
            "C": ("DLR-IEEE-02", "Cyber Motors", "Consumer Durable", "MEDIUM"),
            "H": ("DLR-IEEE-03", "Apex Farm Equipment", "Tractor", "HIGH"),
            "R": ("DLR-IEEE-04", "Metro Used Wheels", "Used Car", "HIGH"),
            "S": ("DLR-IEEE-05", "Standard Commercials", "Commercial Vehicle", "LOW")
        }

        for p_code, (dlr_id, dlr_name, _, risk) in product_map.items():
            bundle.dealers.append({
                "dealer_id": dlr_id,
                "dealer_name": dlr_name,
                "dealer_code": f"DLR-CODE-{p_code}",
                "risk_tier": risk,
                "is_active": True,
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
            })
            seen_dealers.add(dlr_id)

        fraud_ring_members_temp = []

        for row in records:
            tx_id = str(row.get("TransactionID") or row.get("id") or "0")
            app_id = f"APP-IEEE-{tx_id}"
            is_fraud = int(row.get("isFraud", 0)) == 1

            # 1. Location
            addr1 = str(row.get("addr1") or "560001")
            loc_id = f"LOC-IEEE-{addr1}"
            if loc_id not in seen_locations:
                seen_locations.add(loc_id)
                bundle.locations.append({
                    "location_id": loc_id,
                    "pincode": addr1[:6].zfill(6),
                    "district": "Bengaluru Urban",
                    "state": "Karnataka",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 2. Dealer / Product
            p_code = str(row.get("ProductCD") or "W").upper()
            dlr_info = product_map.get(p_code, product_map["W"])
            dealer_id = dlr_info[0]
            loan_type = dlr_info[2]

            # 3. Device
            dev_raw = str(row.get("DeviceInfo") or row.get("id_30") or row.get("id_31") or "Unknown-Device")
            dev_hash = self.hash_str(dev_raw)[:12]
            dev_id = f"DEV-IEEE-{dev_hash}"
            if dev_id not in seen_devices:
                seen_devices.add(dev_id)
                bundle.devices.append({
                    "device_id": dev_id,
                    "device_fingerprint_hash": self.hash_str(dev_raw),
                    "device_model": dev_raw[:50],
                    "os_version": str(row.get("id_30") or "Android/iOS")[:30],
                    "ip_address": f"10.20.{int(tx_id[-3:]) % 255}.1",
                    "is_rooted": "root" in dev_raw.lower() or "jailbreak" in dev_raw.lower(),
                    "is_emulator": "emulator" in dev_raw.lower() or "virtual" in dev_raw.lower(),
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 4. Mobile / Email Domain Proxy
            p_email = str(row.get("P_emaildomain") or "gmail.com")
            mob_num = f"+9198{int(tx_id[-8:]):08d}"
            mob_id = f"MOB-IEEE-{self.hash_str(p_email + mob_num)[:12]}"
            if mob_id not in seen_mobiles:
                seen_mobiles.add(mob_id)
                bundle.mobile_identifiers.append({
                    "mobile_id": mob_id,
                    "mobile_number": mob_num,
                    "sim_hash": self.hash_str(mob_num),
                    "telco_operator": "Jio" if int(tx_id) % 2 == 0 else "Airtel",
                    "is_prepaid": True,
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 5. Bank Account (from Card BIN / Issuer)
            card1 = str(row.get("card1") or "400000")
            card2 = str(row.get("card2") or "100")
            acc_num = f"AC-IEEE-{card1}-{card2}"
            acc_id = f"ACC-IEEE-{self.hash_str(acc_num)[:12]}"
            if acc_id not in seen_accounts:
                seen_accounts.add(acc_id)
                bundle.bank_accounts.append({
                    "account_id": acc_id,
                    "account_number": acc_num,
                    "ifsc_code": "SBIN0001234",
                    "bank_name": "State Bank of India",
                    "account_type": "SAVINGS",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 6. Customer
            cust_seed = f"{card1}_{card2}_{p_email}"
            cust_id = f"CUS-IEEE-{self.hash_str(cust_seed)[:12]}"
            if cust_id not in seen_customers:
                seen_customers.add(cust_id)
                bundle.customers.append({
                    "customer_id": cust_id,
                    "first_name": "Applicant",
                    "last_name": f"User-{tx_id[-4:]}",
                    "date_of_birth": "1992-05-15",
                    "gender": "M",
                    "pan_hash": self.hash_str(f"PAN-{cust_id}"),
                    "aadhaar_hash": self.hash_str(f"AADHAAR-{cust_id}"),
                    "monthly_income": Decimal("48000.00"),
                    "employment_type": "SALARIED",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

            # 7. Application
            amt_raw = float(row.get("TransactionAmt", 1500.0))
            # Convert dollar amounts into proportional INR lending ticket sizes
            requested_amount = Decimal(str(round(amt_raw * 85, 2)))
            if requested_amount < Decimal("10000.00"):
                requested_amount = Decimal("65000.00")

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
                "tenure_months": 24,
                "application_status": "DECLINED" if is_fraud else "APPROVED",
                "rejection_reason": "Identified fraudulent network pattern" if is_fraud else None,
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
            })

            # 8. Fraud Rings tracking (Ground Truth isolation)
            if is_fraud:
                ring_id = f"FR-IEEE-{dev_id}"
                if ring_id not in seen_rings:
                    seen_rings.add(ring_id)
                    bundle.fraud_rings.append({
                        "ring_id": ring_id,
                        "ring_name": f"IEEE Shared Entity Syndicate ({dev_raw[:25]})",
                        "pattern_type": "PATTERN_A_SHARED_DEVICE",
                        "detection_strategy": "PUBLIC_DATASET_IMPORT",
                        "estimated_exposure": Decimal("250000.00"),
                        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                    })
                fraud_ring_members_temp.append({
                    "member_id": f"FRM-IEEE-{tx_id}",
                    "ring_id": ring_id,
                    "entity_type": "APPLICATION",
                    "entity_id": app_id,
                    "role_in_ring": "COLLUSIVE_APPLICANT",
                    "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
                })

        bundle.fraud_ring_members = fraud_ring_members_temp
        return bundle
