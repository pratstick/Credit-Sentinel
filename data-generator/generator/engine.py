import hashlib
import random
from datetime import date, datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

from .models import (
    Customer, Dealer, Device, BankAccount, MobileIdentifier, Location,
    Application, Loan, Payment, FraudRing, FraudRingMember, Dataset
)
from .patterns import (
    generate_killer_demo_scenario,
    generate_pattern_a_shared_device_ring,
    generate_pattern_b_shared_account_ring,
    generate_pattern_c_dealer_ring,
    generate_pattern_d_guarantor_ring,
    generate_pattern_e_geographic_cluster,
    generate_pattern_f_mixed_ring,
)


def _hash_str(val: str) -> str:
    return hashlib.sha256(val.encode('utf-8')).hexdigest()


CITIES_AND_LOCATIONS = [
    ("Chennai", "Tamil Nadu", "600001", 13.0827, 80.2707),
    ("Coimbatore", "Tamil Nadu", "641001", 11.0168, 76.9558),
    ("Madurai", "Tamil Nadu", "625001", 9.9252, 78.1198),
    ("Tiruchirappalli", "Tamil Nadu", "620001", 10.7905, 78.7047),
    ("Salem", "Tamil Nadu", "636001", 11.6643, 78.1460),
    ("Bengaluru", "Karnataka", "560001", 12.9716, 77.5946),
    ("Mysuru", "Karnataka", "570001", 12.2958, 76.6394),
    ("Hyderabad", "Telangana", "500001", 17.3850, 78.4867),
    ("Pune", "Maharashtra", "411001", 18.5204, 73.8567),
    ("Mumbai", "Maharashtra", "400001", 19.0760, 72.8777),
    ("Ahmedabad", "Gujarat", "380001", 23.0225, 72.5714),
    ("Kochi", "Kerala", "682001", 9.9312, 76.2673),
]

INDIAN_FIRST_NAMES = [
    "Aarav", "Aditi", "Ajay", "Amit", "Ananya", "Anil", "Anjali", "Arjun", "Arun",
    "Bhavna", "Chetan", "Deepak", "Divya", "Ganesh", "Gaurav", "Gayatri", "Harish",
    "Karthik", "Kavita", "Lakshmi", "Madhav", "Manish", "Manoj", "Meera", "Mukesh",
    "Naveen", "Neha", "Nikhil", "Pooja", "Pradeep", "Prakash", "Pranav", "Priya",
    "Rahul", "Rajesh", "Ramesh", "Ravi", "Ritu", "Rohan", "Sachin", "Sandhya",
    "Sanjay", "Santosh", "Saravanan", "Shankar", "Shruti", "Sneha", "Srinivas",
    "Suresh", "Swati", "Tarun", "Varun", "Venkatesh", "Vikas", "Vinay", "Vivek"
]

INDIAN_LAST_NAMES = [
    "Agarwal", "Balaji", "Bose", "Chawla", "Deshmukh", "Garg", "Gupta", "Hegde",
    "Iyer", "Jain", "Joshi", "Kapoor", "Kulkarni", "Kumar", "Mehta", "Menon",
    "Mishra", "Murthy", "Nair", "Natarajan", "Patel", "Patil", "Pillai", "Prasad",
    "Raman", "Rao", "Reddy", "Saha", "Sen", "Sharma", "Shetty", "Singh", "Srinivasan",
    "Sundaram", "Varma", "Verma", "Yadav"
]

DEVICE_MODELS = [
    ("Samsung Galaxy M14", "Android 14"),
    ("Samsung Galaxy A15", "Android 14"),
    ("Redmi 12 5G", "Android 13"),
    ("Redmi Note 13 Pro", "Android 14"),
    ("Realme Narzo 60x", "Android 13"),
    ("Realme 11x 5G", "Android 13"),
    ("Vivo T2x 5G", "Android 13"),
    ("Vivo Y200", "Android 14"),
    ("Oppo A78", "Android 13"),
    ("POCO M6 Pro", "Android 14"),
    ("Motorola G54", "Android 14"),
    ("OnePlus Nord CE 3", "Android 14"),
    ("iPhone 13", "iOS 17.2"),
    ("iPhone 14", "iOS 17.4"),
]

BANKS = [
    ("State Bank of India", "SBIN000"),
    ("HDFC Bank", "HDFC000"),
    ("ICICI Bank", "ICIC000"),
    ("Axis Bank", "AXIS000"),
    ("Kotak Mahindra Bank", "KKBK000"),
    ("Punjab National Bank", "PUNB000"),
    ("Bank of Baroda", "BARB000"),
    ("Canara Bank", "CNRB000"),
    ("Indian Bank", "IDIB000"),
    ("Union Bank of India", "UBIN000")
]

DEALER_PREFIXES = [
    "TVS Prime Motors", "Sri Lakshmi Automobiles", "Velocity Two-Wheelers",
    "Southern Wheelz Auto", "Apex Motors & Mobility", "Sri Balaji TVS Agencies",
    "Kaveri Auto Enterprises", "Royal Rider Motors", "City Speed Autos", "Universal Mobility Hub"
]


class SyntheticDataGenerator:
    """Deterministic, seeded synthetic data generator for TVS Credit Sentinel."""

    def __init__(self, seed: int = 42, base_date: Optional[datetime] = None):
        self.seed = seed
        self.rng = random.Random(seed)
        self.base_date = base_date or datetime(2026, 8, 20, 10, 0, 0, tzinfo=timezone.utc)

    def generate(self, scale: str = "small") -> Dataset:
        """
        Generates a complete dataset with normal transactions and injected fraud rings.
        Supported scale tiers: 'small', 'medium', 'large'
        """
        scale_config = {
            "small": {"num_customers": 120, "num_dealers": 10, "num_devices": 60, "num_mobiles": 80, "num_accounts": 70, "num_apps": 150, "ring_multipliers": 1},
            "medium": {"num_customers": 1200, "num_dealers": 40, "num_devices": 600, "num_mobiles": 800, "num_accounts": 700, "num_apps": 1800, "ring_multipliers": 3},
            "large": {"num_customers": 8000, "num_dealers": 150, "num_devices": 4000, "num_mobiles": 5500, "num_accounts": 4500, "num_apps": 12000, "ring_multipliers": 8},
        }.get(scale.lower(), {"num_customers": 120, "num_dealers": 10, "num_devices": 60, "num_mobiles": 80, "num_accounts": 70, "num_apps": 150, "ring_multipliers": 1})

        dataset = Dataset()

        # 1. Generate standard Locations
        for i, (city, state, pincode, lat, lon) in enumerate(CITIES_AND_LOCATIONS):
            loc = Location(
                location_id=f"LOC-{i+1:04d}",
                pincode=pincode,
                city=city,
                state=state,
                latitude=lat,
                longitude=lon,
                created_at=self.base_date - timedelta(days=365)
            )
            dataset.locations.append(loc)

        # 2. Generate standard Dealers
        num_dealers = scale_config["num_dealers"]
        for i in range(num_dealers):
            loc = self.rng.choice(dataset.locations)
            dname_prefix = DEALER_PREFIXES[i % len(DEALER_PREFIXES)]
            dealer = Dealer(
                dealer_id=f"DLR-{i+1:04d}",
                dealer_name=f"{dname_prefix} {loc.city} #{i+1}",
                dealer_code=f"DLR-CODE-{i+1:04d}",
                city=loc.city,
                state=loc.state,
                pincode=loc.pincode,
                status="ACTIVE",
                risk_tier="LOW" if self.rng.random() > 0.15 else "MEDIUM",
                created_at=self.base_date - timedelta(days=self.rng.randint(90, 365))
            )
            dataset.dealers.append(dealer)

        # 3. Generate baseline normal Customers
        num_customers = scale_config["num_customers"]
        for i in range(num_customers):
            fn = self.rng.choice(INDIAN_FIRST_NAMES)
            ln = self.rng.choice(INDIAN_LAST_NAMES)
            birth_year = self.rng.randint(1975, 2003)
            birth_month = self.rng.randint(1, 12)
            birth_day = self.rng.randint(1, 28)
            raw_phone = f"+9198{self.rng.randint(10000000, 99999999)}"
            raw_email = f"{fn.lower()}.{ln.lower()}{i+1}@tvs-synthetic.in"
            raw_nat_id = f"{fn[:3].upper()}P{ln[:2].upper()}{self.rng.randint(1000, 9999)}K"

            cus = Customer(
                customer_id=f"CUS-{i+1:05d}",
                first_name=fn,
                last_name=ln,
                dob=date(birth_year, birth_month, birth_day),
                phone_hash=_hash_str(raw_phone),
                email_hash=_hash_str(raw_email),
                national_id_hash=_hash_str(raw_nat_id),
                monthly_income=float(self.rng.randint(20, 120) * 1000),
                employment_type=self.rng.choice(["SALARIED", "SELF_EMPLOYED", "PROFESSIONAL", "AGRICULTURE"]),
                created_at=self.base_date - timedelta(days=self.rng.randint(30, 300)),
                updated_at=self.base_date - timedelta(days=self.rng.randint(0, 20))
            )
            dataset.customers.append(cus)

        # 4. Generate baseline Devices
        num_devices = scale_config["num_devices"]
        for i in range(num_devices):
            model, os_ver = self.rng.choice(DEVICE_MODELS)
            dev = Device(
                device_id=f"DEV-{i+1:05d}",
                device_fingerprint_hash=_hash_str(f"synth-device-fp-{i+1}-{self.seed}"),
                device_model=model,
                os_version=os_ver,
                ip_address_hash=_hash_str(f"172.16.{i % 250}.{self.rng.randint(1, 254)}"),
                first_seen_at=self.base_date - timedelta(days=self.rng.randint(30, 250)),
                last_seen_at=self.base_date - timedelta(days=self.rng.randint(0, 10))
            )
            dataset.devices.append(dev)

        # 5. Generate baseline Mobile Identifiers
        num_mobiles = scale_config["num_mobiles"]
        for i in range(num_mobiles):
            raw_phone = f"+9197{self.rng.randint(10000000, 99999999)}"
            mob = MobileIdentifier(
                mobile_id=f"MOB-{i+1:05d}",
                phone_hash=_hash_str(raw_phone),
                sim_operator=self.rng.choice(["Airtel", "Jio", "Vi", "BSNL"]),
                first_seen_at=self.base_date - timedelta(days=self.rng.randint(30, 250)),
                last_seen_at=self.base_date - timedelta(days=self.rng.randint(0, 10))
            )
            dataset.mobile_identifiers.append(mob)

        # 6. Generate baseline Bank Accounts
        num_accounts = scale_config["num_accounts"]
        for i in range(num_accounts):
            bank_name, ifsc_prefix = self.rng.choice(BANKS)
            acc_num = f"{self.rng.randint(1000000000, 9999999999)}"
            acc = BankAccount(
                account_id=f"ACC-{i+1:05d}",
                account_number_hash=_hash_str(acc_num),
                ifsc_code=f"{ifsc_prefix}{self.rng.randint(1000, 9999)}",
                bank_name=bank_name,
                account_type=self.rng.choice(["SAVINGS", "CURRENT"]),
                created_at=self.base_date - timedelta(days=self.rng.randint(40, 300))
            )
            dataset.bank_accounts.append(acc)

        # 7. Generate baseline legitimate Applications, Loans, and Payments
        num_apps = scale_config["num_apps"]
        loan_types = ["TWO_WHEELER", "USED_CAR", "CONSUMER_DURABLE", "TRACTOR_LOAN"]
        for i in range(num_apps):
            cus = self.rng.choice(dataset.customers)
            dlr = self.rng.choice(dataset.dealers)
            dev = self.rng.choice(dataset.devices)
            mob = self.rng.choice(dataset.mobile_identifiers)
            acc = self.rng.choice(dataset.bank_accounts)
            loc = self.rng.choice(dataset.locations)
            ltype = self.rng.choice(loan_types)

            amount = {
                "TWO_WHEELER": float(self.rng.randint(45, 150) * 1000),
                "USED_CAR": float(self.rng.randint(180, 450) * 1000),
                "CONSUMER_DURABLE": float(self.rng.randint(20, 80) * 1000),
                "TRACTOR_LOAN": float(self.rng.randint(300, 750) * 1000),
            }[ltype]

            tenure = {
                "TWO_WHEELER": self.rng.choice([12, 18, 24, 36]),
                "USED_CAR": self.rng.choice([24, 36, 48, 60]),
                "CONSUMER_DURABLE": self.rng.choice([6, 9, 12, 18]),
                "TRACTOR_LOAN": self.rng.choice([36, 48, 60, 84]),
            }[ltype]

            app_date = cus.created_at + timedelta(days=self.rng.randint(1, 20), hours=self.rng.randint(0, 23))
            if app_date > self.base_date:
                app_date = self.base_date - timedelta(hours=self.rng.randint(1, 48))

            app_status = self.rng.choice(["APPROVED", "APPROVED", "APPROVED", "SUBMITTED", "UNDER_REVIEW", "REJECTED"])

            guarantor = None
            if self.rng.random() < 0.25:
                other_cus = self.rng.choice(dataset.customers)
                if other_cus.customer_id != cus.customer_id:
                    guarantor = other_cus.customer_id

            app = Application(
                application_id=f"APP-{i+1:05d}",
                customer_id=cus.customer_id,
                dealer_id=dlr.dealer_id,
                device_id=dev.device_id,
                mobile_id=mob.mobile_id,
                bank_account_id=acc.account_id,
                location_id=loc.location_id,
                guarantor_customer_id=guarantor,
                loan_type=ltype,
                requested_amount=amount,
                tenure_months=tenure,
                application_status=app_status,
                created_at=app_date,
                updated_at=app_date + timedelta(hours=self.rng.randint(1, 6))
            )
            dataset.applications.append(app)

            # If application was approved, create Loan and Payments
            if app_status == "APPROVED":
                disbursement_date = (app_date + timedelta(days=2)).date()
                loan = Loan(
                    loan_id=f"LON-{i+1:05d}",
                    application_id=app.application_id,
                    customer_id=cus.customer_id,
                    principal_amount=amount,
                    interest_rate=round(self.rng.uniform(9.5, 14.5), 2),
                    tenure_months=tenure,
                    disbursement_date=disbursement_date,
                    status="ACTIVE",
                    created_at=app_date + timedelta(days=2),
                    updated_at=app_date + timedelta(days=2)
                )
                dataset.loans.append(loan)

                # Generate installment payments up to base_date
                monthly_installment = round(amount / tenure, 2)
                cur_due = disbursement_date + timedelta(days=30)
                pay_count = 0
                while cur_due <= self.base_date.date() and pay_count < 6:
                    pay_count += 1
                    is_paid = self.rng.random() > 0.08
                    payment = Payment(
                        payment_id=f"PAY-{loan.loan_id}-{pay_count:02d}",
                        loan_id=loan.loan_id,
                        amount=monthly_installment,
                        due_date=cur_due,
                        paid_date=cur_due - timedelta(days=self.rng.randint(0, 3)) if is_paid else None,
                        payment_status="PAID" if is_paid else "MISSED",
                        created_at=datetime.combine(cur_due, datetime.min.time(), tzinfo=timezone.utc)
                    )
                    dataset.payments.append(payment)
                    cur_due = cur_due + timedelta(days=30)

        # 8. Generate and inject the "Killer Demo" scenario
        demo_dataset, target_app_id = generate_killer_demo_scenario(self.base_date)
        self._merge_dataset(dataset, demo_dataset)

        # 9. Generate and inject Pattern A to F Fraud Rings
        multiplier = scale_config["ring_multipliers"]
        for m in range(multiplier):
            ring_idx = m + 1
            p_a = generate_pattern_a_shared_device_ring(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_a)

            p_b = generate_pattern_b_shared_account_ring(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_b)

            p_c = generate_pattern_c_dealer_ring(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_c)

            p_d = generate_pattern_d_guarantor_ring(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_d)

            p_e = generate_pattern_e_geographic_cluster(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_e)

            p_f = generate_pattern_f_mixed_ring(self.rng, ring_idx, self.base_date)
            self._merge_dataset(dataset, p_f)

        return dataset

    def _merge_dataset(self, target: Dataset, source: Dataset) -> None:
        target.locations.extend(source.locations)
        target.dealers.extend(source.dealers)
        target.customers.extend(source.customers)
        target.devices.extend(source.devices)
        target.mobile_identifiers.extend(source.mobile_identifiers)
        target.bank_accounts.extend(source.bank_accounts)
        target.applications.extend(source.applications)
        target.loans.extend(source.loans)
        target.payments.extend(source.payments)
        target.risk_decisions.extend(source.risk_decisions)
        target.alerts.extend(source.alerts)
        target.audit_logs.extend(source.audit_logs)
        target.fraud_rings.extend(source.fraud_rings)
        target.fraud_ring_members.extend(source.fraud_ring_members)

