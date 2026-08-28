import hashlib
import random
from datetime import date, datetime, timedelta, timezone
from typing import Tuple, List, Dict, Any

from .models import (
    Customer, Dealer, Device, BankAccount, MobileIdentifier, Location,
    Application, Loan, Payment, FraudRing, FraudRingMember, Dataset
)


def _hash_str(val: str) -> str:
    return hashlib.sha256(val.encode('utf-8')).hexdigest()


def generate_killer_demo_scenario(base_date: datetime) -> Tuple[Dataset, str]:
    """
    Builds the deterministic 'Killer Demo' scenario:
    - Target applicant: Rahul Kumar (APP-DEMO-001, CUS-DEMO-001)
    - Loan request: ₹1,20,000 for TWO_WHEELER
    - Individual direct risk: Low (stable salary ₹45,000, salaried, valid KYC)
    - Hidden network links: Connected to shared device DEV-RING-DEMO-01,
      rogue dealer DLR-RING-DEMO-01, and reused mobile MOB-RING-DEMO-01
      shared with 5 other collusive synthetic applicants in Fraud Ring FR-DEMO-001.
    """
    dataset = Dataset()
    ring_id = "FR-DEMO-001"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name="Syndicate Alpha - Urban Collusion Network",
        pattern_type="MIXED_RING",
        description="Collusive syndicate sharing high-frequency devices and routing through a flagged dealer.",
        estimated_exposure=720000.0,
        created_at=base_date
    )
    dataset.fraud_rings.append(ring)

    # Shared entities
    shared_device = Device(
        device_id="DEV-RING-DEMO-01",
        device_fingerprint_hash=_hash_str("fp-demo-ring-device-01"),
        device_model="Xiaomi Redmi Note 12",
        os_version="Android 13",
        ip_address_hash=_hash_str("192.168.10.45"),
        first_seen_at=base_date - timedelta(days=20),
        last_seen_at=base_date
    )
    dataset.devices.append(shared_device)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="DEVICE", entity_id=shared_device.device_id,
        role_description="Primary shared mobile terminal", is_ground_truth=True, created_at=base_date
    ))

    shared_mobile = MobileIdentifier(
        mobile_id="MOB-RING-DEMO-01",
        phone_hash=_hash_str("+919876543210"),
        sim_operator="Airtel",
        first_seen_at=base_date - timedelta(days=25),
        last_seen_at=base_date
    )
    dataset.mobile_identifiers.append(shared_mobile)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="MOBILE", entity_id=shared_mobile.mobile_id,
        role_description="Recycled contact number", is_ground_truth=True, created_at=base_date
    ))

    flagged_dealer = Dealer(
        dealer_id="DLR-RING-DEMO-01",
        dealer_name="Velocity Motors & Retail",
        dealer_code="DLR-TN-0482",
        city="Chennai",
        state="Tamil Nadu",
        pincode="600002",
        status="ACTIVE",
        risk_tier="HIGH",
        created_at=base_date - timedelta(days=90)
    )
    dataset.dealers.append(flagged_dealer)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="DEALER", entity_id=flagged_dealer.dealer_id,
        role_description="Collusive point of sale", is_ground_truth=True, created_at=base_date
    ))

    mule_account = BankAccount(
        account_id="ACC-RING-DEMO-01",
        account_number_hash=_hash_str("5010048291039"),
        ifsc_code="HDFC0000004",
        bank_name="HDFC Bank",
        account_type="SAVINGS",
        created_at=base_date - timedelta(days=40)
    )
    dataset.bank_accounts.append(mule_account)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="BANK_ACCOUNT", entity_id=mule_account.account_id,
        role_description="Mule disbursement account", is_ground_truth=True, created_at=base_date
    ))

    loc = Location(
        location_id="LOC-DEMO-01",
        pincode="600002",
        city="Chennai",
        state="Tamil Nadu",
        latitude=13.0827,
        longitude=80.2707,
        created_at=base_date - timedelta(days=120)
    )
    dataset.locations.append(loc)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="LOCATION", entity_id=loc.location_id,
        role_description="Syndicate geographic focal point", is_ground_truth=True, created_at=base_date
    ))

    # Target Applicant: Rahul Kumar (Clean individual metrics)
    target_customer = Customer(
        customer_id="CUS-DEMO-001",
        first_name="Rahul",
        last_name="Kumar",
        dob=date(1994, 6, 15),
        phone_hash=_hash_str("+919876543210"), # matches shared mobile
        email_hash=_hash_str("rahul.kumar.demo@example.com"),
        national_id_hash=_hash_str("ABCDE1234F"),
        monthly_income=45000.0,
        employment_type="SALARIED",
        created_at=base_date - timedelta(hours=2),
        updated_at=base_date - timedelta(hours=2)
    )
    dataset.customers.append(target_customer)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="CUSTOMER", entity_id=target_customer.customer_id,
        role_description="Target application persona (Rahul Kumar)", is_ground_truth=True, created_at=base_date
    ))

    target_app = Application(
        application_id="APP-DEMO-001",
        customer_id=target_customer.customer_id,
        dealer_id=flagged_dealer.dealer_id,
        device_id=shared_device.device_id,
        mobile_id=shared_mobile.mobile_id,
        bank_account_id=mule_account.account_id,
        location_id=loc.location_id,
        guarantor_customer_id=None,
        loan_type="TWO_WHEELER",
        requested_amount=120000.0,
        tenure_months=24,
        application_status="SUBMITTED",
        created_at=base_date - timedelta(hours=1),
        updated_at=base_date - timedelta(hours=1)
    )
    dataset.applications.append(target_app)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="APPLICATION", entity_id=target_app.application_id,
        role_description="Killer demo target application", is_ground_truth=True, created_at=base_date
    ))

    # 5 Collusive accomplices in the same ring
    accomplice_names = [
        ("Vikas", "Sharma"), ("Sunil", "Verma"), ("Amit", "Patel"),
        ("Karthik", "Raman"), ("Priya", "Nair")
    ]
    for i, (fn, ln) in enumerate(accomplice_names, start=2):
        cus_id = f"CUS-DEMO-00{i}"
        app_id = f"APP-DEMO-00{i}"
        cus = Customer(
            customer_id=cus_id,
            first_name=fn,
            last_name=ln,
            dob=date(1990 + i, (i % 12) + 1, (i * 3) % 28 + 1),
            phone_hash=_hash_str(f"+9198765432{i:02d}"),
            email_hash=_hash_str(f"{fn.lower()}.{ln.lower()}@example.com"),
            national_id_hash=_hash_str(f"XYZAB{i:04d}K"),
            monthly_income=32000.0 + (i * 2500),
            employment_type="SELF_EMPLOYED",
            created_at=base_date - timedelta(days=i * 3),
            updated_at=base_date - timedelta(days=i * 3)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus.customer_id,
            role_description=f"Syndicate member {i}", is_ground_truth=True, created_at=base_date
        ))

        app = Application(
            application_id=app_id,
            customer_id=cus.customer_id,
            dealer_id=flagged_dealer.dealer_id,
            device_id=shared_device.device_id, # shared device
            mobile_id=shared_mobile.mobile_id if i % 2 == 0 else shared_mobile.mobile_id,
            bank_account_id=mule_account.account_id, # shared account
            location_id=loc.location_id,
            guarantor_customer_id=target_customer.customer_id if i == 2 else None,
            loan_type="TWO_WHEELER" if i % 2 == 0 else "USED_CAR",
            requested_amount=100000.0 + (i * 10000),
            tenure_months=24,
            application_status="APPROVED" if i > 3 else "UNDER_REVIEW",
            created_at=base_date - timedelta(days=i * 2),
            updated_at=base_date - timedelta(days=i * 2)
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app.application_id,
            role_description=f"Syndicate application {i}", is_ground_truth=True, created_at=base_date
        ))

    return dataset, target_app.application_id


def generate_pattern_a_shared_device_ring(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern A: Shared Device Ring - Multiple unrelated identities sharing 1-2 devices."""
    dataset = Dataset()
    ring_id = f"FR-A-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Device Farm Syndicate #{ring_index}",
        pattern_type="SHARED_DEVICE",
        description="High volume of unrelated loan applicants funneling through 2 shared device fingerprints.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=15)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-A-{ring_index:03d}",
        pincode=f"6000{ring_index:02d}",
        city="Chennai",
        state="Tamil Nadu",
        latitude=13.0827 + (ring_index * 0.005),
        longitude=80.2707 + (ring_index * 0.005),
        created_at=base_date - timedelta(days=180)
    )
    dataset.locations.append(loc)

    dealer = Dealer(
        dealer_id=f"DLR-A-{ring_index:03d}",
        dealer_name=f"Device Hub Auto #{ring_index}",
        dealer_code=f"DLR-A-{ring_index:03d}",
        city="Chennai",
        state="Tamil Nadu",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="MEDIUM",
        created_at=base_date - timedelta(days=120)
    )
    dataset.dealers.append(dealer)

    dev1 = Device(
        device_id=f"DEV-A-{ring_index:03d}-1",
        device_fingerprint_hash=_hash_str(f"device-farm-a-{ring_index}-1"),
        device_model="Samsung Galaxy M14",
        os_version="Android 14",
        ip_address_hash=_hash_str(f"10.0.1.{ring_index}"),
        first_seen_at=base_date - timedelta(days=20),
        last_seen_at=base_date - timedelta(days=1)
    )
    dev2 = Device(
        device_id=f"DEV-A-{ring_index:03d}-2",
        device_fingerprint_hash=_hash_str(f"device-farm-a-{ring_index}-2"),
        device_model="Realme Narzo 50",
        os_version="Android 13",
        ip_address_hash=_hash_str(f"10.0.1.{ring_index + 50}"),
        first_seen_at=base_date - timedelta(days=18),
        last_seen_at=base_date
    )
    dataset.devices.extend([dev1, dev2])
    for dev in (dev1, dev2):
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="DEVICE", entity_id=dev.device_id,
            role_description="Shared emulator / device farm terminal", is_ground_truth=True, created_at=base_date
        ))

    num_applicants = rng.randint(8, 15)
    total_exposure = 0.0

    first_names = ["Arun", "Deepak", "Manoj", "Suresh", "Ramesh", "Pooja", "Anil", "Sneha", "Kavita", "Gaurav", "Rohit", "Nitin", "Meena", "Vijay", "Divya"]
    last_names = ["Iyer", "Sharma", "Reddy", "Patil", "Deshmukh", "Singh", "Gupta", "Yadav", "Joshi", "Mishra"]

    for i in range(num_applicants):
        fn = rng.choice(first_names)
        ln = rng.choice(last_names)
        cus_id = f"CUS-A-{ring_index:03d}-{i:02d}"
        app_id = f"APP-A-{ring_index:03d}-{i:02d}"
        mob_id = f"MOB-A-{ring_index:03d}-{i:02d}"
        acc_id = f"ACC-A-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=fn,
            last_name=ln,
            dob=date(rng.randint(1980, 2002), rng.randint(1, 12), rng.randint(1, 28)),
            phone_hash=_hash_str(f"+9191000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"{fn.lower()}.{ln.lower()}{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-A-{ring_index}-{i}"),
            monthly_income=float(rng.randint(22000, 48000)),
            employment_type=rng.choice(["SALARIED", "SELF_EMPLOYED"]),
            created_at=base_date - timedelta(days=rng.randint(2, 14)),
            updated_at=base_date - timedelta(days=1)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Synthetic borrower identity", is_ground_truth=True, created_at=base_date
        ))

        mob = MobileIdentifier(
            mobile_id=mob_id,
            phone_hash=_hash_str(f"+9191000{ring_index:03d}{i:02d}"),
            sim_operator=rng.choice(["Jio", "Airtel", "Vi"]),
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.mobile_identifiers.append(mob)

        acc = BankAccount(
            account_id=acc_id,
            account_number_hash=_hash_str(f"acc-a-{ring_index}-{i}"),
            ifsc_code=f"SBIN000{ring_index:04d}",
            bank_name="State Bank of India",
            account_type="SAVINGS",
            created_at=cus.created_at
        )
        dataset.bank_accounts.append(acc)

        amount = float(rng.randint(60, 160) * 1000)
        total_exposure += amount

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id,
            device_id=dev1.device_id if i % 2 == 0 else dev2.device_id,
            mobile_id=mob_id,
            bank_account_id=acc_id,
            location_id=loc.location_id,
            guarantor_customer_id=None,
            loan_type=rng.choice(["TWO_WHEELER", "CONSUMER_DURABLE"]),
            requested_amount=amount,
            tenure_months=rng.choice([12, 18, 24]),
            application_status=rng.choice(["SUBMITTED", "UNDER_REVIEW", "APPROVED"]),
            created_at=cus.created_at + timedelta(hours=rng.randint(1, 12)),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Device-farmed loan application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset


def generate_pattern_b_shared_account_ring(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern B: Shared Bank Account Ring - Disparate applicants routing to common mule accounts."""
    dataset = Dataset()
    ring_id = f"FR-B-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Mule Account Ring #{ring_index}",
        pattern_type="SHARED_ACCOUNT",
        description="Multiple borrower identities funneling disbursements into a single shared beneficiary bank account.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=25)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-B-{ring_index:03d}",
        pincode="560001",
        city="Bengaluru",
        state="Karnataka",
        latitude=12.9716 + (ring_index * 0.003),
        longitude=77.5946 + (ring_index * 0.003),
        created_at=base_date - timedelta(days=150)
    )
    dataset.locations.append(loc)

    dealer = Dealer(
        dealer_id=f"DLR-B-{ring_index:03d}",
        dealer_name=f"Metro Auto Galleria #{ring_index}",
        dealer_code=f"DLR-B-{ring_index:03d}",
        city="Bengaluru",
        state="Karnataka",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="LOW",
        created_at=base_date - timedelta(days=100)
    )
    dataset.dealers.append(dealer)

    mule_acc = BankAccount(
        account_id=f"ACC-B-{ring_index:03d}-MULE",
        account_number_hash=_hash_str(f"mule-bank-acc-b-{ring_index}"),
        ifsc_code="ICIC0001248",
        bank_name="ICICI Bank",
        account_type="CURRENT",
        created_at=base_date - timedelta(days=60)
    )
    dataset.bank_accounts.append(mule_acc)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="BANK_ACCOUNT", entity_id=mule_acc.account_id,
        role_description="Mule aggregation bank account", is_ground_truth=True, created_at=base_date
    ))

    num_applicants = rng.randint(6, 12)
    total_exposure = 0.0
    names = [("Sanjay", "Rao"), ("Harish", "Kapoor"), ("Geeta", "Bose"), ("Alok", "Nath"), ("Pooja", "Hegde"), ("Tarun", "Das")]

    for i in range(num_applicants):
        fn, ln = names[i % len(names)]
        cus_id = f"CUS-B-{ring_index:03d}-{i:02d}"
        app_id = f"APP-B-{ring_index:03d}-{i:02d}"
        dev_id = f"DEV-B-{ring_index:03d}-{i:02d}"
        mob_id = f"MOB-B-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=fn,
            last_name=f"{ln}-{i}",
            dob=date(1985 + (i % 15), (i % 12) + 1, (i * 2) % 28 + 1),
            phone_hash=_hash_str(f"+9192000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"user.b.{ring_index}.{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-B-{ring_index}-{i}"),
            monthly_income=float(rng.randint(28000, 55000)),
            employment_type="SALARIED",
            created_at=base_date - timedelta(days=rng.randint(5, 20)),
            updated_at=base_date - timedelta(days=1)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Synthetic mule recruiter identity", is_ground_truth=True, created_at=base_date
        ))

        dev = Device(
            device_id=dev_id,
            device_fingerprint_hash=_hash_str(f"dev-b-hash-{ring_index}-{i}"),
            device_model="OnePlus Nord CE 3",
            os_version="Android 14",
            ip_address_hash=_hash_str(f"192.168.2.{i}"),
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.devices.append(dev)

        mob = MobileIdentifier(
            mobile_id=mob_id,
            phone_hash=_hash_str(f"+9192000{ring_index:03d}{i:02d}"),
            sim_operator="Jio",
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.mobile_identifiers.append(mob)

        amount = float(rng.randint(90, 220) * 1000)
        total_exposure += amount

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id,
            device_id=dev_id,
            mobile_id=mob_id,
            bank_account_id=mule_acc.account_id, # All converge on mule account
            location_id=loc.location_id,
            guarantor_customer_id=None,
            loan_type="USED_CAR" if i % 2 == 0 else "TWO_WHEELER",
            requested_amount=amount,
            tenure_months=36,
            application_status="SUBMITTED",
            created_at=cus.created_at + timedelta(hours=3),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Mule payout routed application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset


def generate_pattern_c_dealer_ring(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern C: Dealer Collusion Ring - High concentration of fraudulent applications through a rogue dealer."""
    dataset = Dataset()
    ring_id = f"FR-C-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Rogue Dealer Syndicate #{ring_index}",
        pattern_type="DEALER_RING",
        description="Rogue auto-dealership systematically generating inflated ghost loan applications.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=45)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-C-{ring_index:03d}",
        pincode="641001",
        city="Coimbatore",
        state="Tamil Nadu",
        latitude=11.0168 + (ring_index * 0.002),
        longitude=76.9558 + (ring_index * 0.002),
        created_at=base_date - timedelta(days=200)
    )
    dataset.locations.append(loc)

    dealer = Dealer(
        dealer_id=f"DLR-C-{ring_index:03d}",
        dealer_name=f"Apex Auto Galleria #{ring_index}",
        dealer_code=f"DLR-ROGUE-{ring_index:03d}",
        city="Coimbatore",
        state="Tamil Nadu",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="HIGH",
        created_at=base_date - timedelta(days=180)
    )
    dataset.dealers.append(dealer)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="DEALER", entity_id=dealer.dealer_id,
        role_description="Rogue merchant / dealer hub", is_ground_truth=True, created_at=base_date
    ))

    num_apps = rng.randint(10, 20)
    total_exposure = 0.0

    for i in range(num_apps):
        cus_id = f"CUS-C-{ring_index:03d}-{i:02d}"
        app_id = f"APP-C-{ring_index:03d}-{i:02d}"
        dev_id = f"DEV-C-{ring_index:03d}-{i:02d}"
        mob_id = f"MOB-C-{ring_index:03d}-{i:02d}"
        acc_id = f"ACC-C-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=f"ApplicantC{i}",
            last_name="DealerCluster",
            dob=date(1988 + (i % 12), (i % 12) + 1, (i * 2) % 28 + 1),
            phone_hash=_hash_str(f"+9193000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"applicant.c.{ring_index}.{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-C-{ring_index}-{i}"),
            monthly_income=float(rng.randint(20000, 35000)),
            employment_type="SELF_EMPLOYED",
            created_at=base_date - timedelta(days=rng.randint(10, 40)),
            updated_at=base_date - timedelta(days=5)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Inflated invoice borrower", is_ground_truth=True, created_at=base_date
        ))

        dev = Device(
            device_id=dev_id,
            device_fingerprint_hash=_hash_str(f"dev-c-hash-{ring_index}-{i}"),
            device_model="Vivo Y200",
            os_version="Android 13",
            ip_address_hash=_hash_str(f"192.168.3.{i}"),
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.devices.append(dev)

        mob = MobileIdentifier(
            mobile_id=mob_id,
            phone_hash=_hash_str(f"+9193000{ring_index:03d}{i:02d}"),
            sim_operator="Airtel",
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.mobile_identifiers.append(mob)

        acc = BankAccount(
            account_id=acc_id,
            account_number_hash=_hash_str(f"acc-c-hash-{ring_index}-{i}"),
            ifsc_code="KKBK0008123",
            bank_name="Kotak Mahindra Bank",
            account_type="SAVINGS",
            created_at=cus.created_at
        )
        dataset.bank_accounts.append(acc)

        amount = float(rng.randint(150, 300) * 1000)
        total_exposure += amount

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id, # All facilitated by collusive dealer
            device_id=dev_id,
            mobile_id=mob_id,
            bank_account_id=acc_id,
            location_id=loc.location_id,
            guarantor_customer_id=None,
            loan_type="USED_CAR",
            requested_amount=amount,
            tenure_months=36,
            application_status=rng.choice(["APPROVED", "SUBMITTED", "UNDER_REVIEW"]),
            created_at=cus.created_at + timedelta(hours=4),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Inflated dealer loan application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset


def generate_pattern_d_guarantor_ring(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern D: Common Guarantor Ring - Central guarantor linking otherwise distinct applicants."""
    dataset = Dataset()
    ring_id = f"FR-D-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Guarantor Nexus #{ring_index}",
        pattern_type="GUARANTOR_RING",
        description="Serial guarantor vouching for multiple high-risk borrowers in rapid succession.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=30)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-D-{ring_index:03d}",
        pincode="500001",
        city="Hyderabad",
        state="Telangana",
        latitude=17.3850 + (ring_index * 0.003),
        longitude=78.4867 + (ring_index * 0.003),
        created_at=base_date - timedelta(days=160)
    )
    dataset.locations.append(loc)

    dealer = Dealer(
        dealer_id=f"DLR-D-{ring_index:03d}",
        dealer_name=f"Apex Guarantor Outlet #{ring_index}",
        dealer_code=f"DLR-D-{ring_index:03d}",
        city="Hyderabad",
        state="Telangana",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="LOW",
        created_at=base_date - timedelta(days=140)
    )
    dataset.dealers.append(dealer)

    # Master Guarantor
    guarantor = Customer(
        customer_id=f"CUS-D-{ring_index:03d}-G0",
        first_name="Mahesh",
        last_name="Chawla",
        dob=date(1975, 4, 12),
        phone_hash=_hash_str(f"+9194000{ring_index:03d}00"),
        email_hash=_hash_str(f"guarantor.nexus.{ring_index}@example.com"),
        national_id_hash=_hash_str(f"NAT-D-GUARANTOR-{ring_index}"),
        monthly_income=95000.0,
        employment_type="BUSINESS",
        created_at=base_date - timedelta(days=120),
        updated_at=base_date - timedelta(days=10)
    )
    dataset.customers.append(guarantor)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="CUSTOMER", entity_id=guarantor.customer_id,
        role_description="Serial cross-guarantor nexus", is_ground_truth=True, created_at=base_date
    ))

    num_borrowers = rng.randint(5, 10)
    total_exposure = 0.0

    for i in range(1, num_borrowers + 1):
        cus_id = f"CUS-D-{ring_index:03d}-{i:02d}"
        app_id = f"APP-D-{ring_index:03d}-{i:02d}"
        dev_id = f"DEV-D-{ring_index:03d}-{i:02d}"
        mob_id = f"MOB-D-{ring_index:03d}-{i:02d}"
        acc_id = f"ACC-D-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=f"GuaranteedBorrower{i}",
            last_name="Nexus",
            dob=date(1992 + (i % 8), (i % 12) + 1, (i * 2) % 28 + 1),
            phone_hash=_hash_str(f"+9194000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"borrower.d.{ring_index}.{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-D-{ring_index}-{i}"),
            monthly_income=float(rng.randint(25000, 42000)),
            employment_type="SALARIED",
            created_at=base_date - timedelta(days=rng.randint(5, 25)),
            updated_at=base_date - timedelta(days=2)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Sponsored borrower", is_ground_truth=True, created_at=base_date
        ))

        dev = Device(
            device_id=dev_id,
            device_fingerprint_hash=_hash_str(f"dev-d-hash-{ring_index}-{i}"),
            device_model="Oppo Reno 10",
            os_version="Android 14",
            ip_address_hash=_hash_str(f"192.168.4.{i}"),
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.devices.append(dev)

        mob = MobileIdentifier(
            mobile_id=mob_id,
            phone_hash=_hash_str(f"+9194000{ring_index:03d}{i:02d}"),
            sim_operator="Jio",
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.mobile_identifiers.append(mob)

        acc = BankAccount(
            account_id=acc_id,
            account_number_hash=_hash_str(f"acc-d-hash-{ring_index}-{i}"),
            ifsc_code="AXIS0000456",
            bank_name="Axis Bank",
            account_type="SAVINGS",
            created_at=cus.created_at
        )
        dataset.bank_accounts.append(acc)

        amount = float(rng.randint(80, 180) * 1000)
        total_exposure += amount

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id,
            device_id=dev_id,
            mobile_id=mob_id,
            bank_account_id=acc_id,
            location_id=loc.location_id,
            guarantor_customer_id=guarantor.customer_id, # Linked to central guarantor
            loan_type="TWO_WHEELER",
            requested_amount=amount,
            tenure_months=24,
            application_status="SUBMITTED",
            created_at=cus.created_at + timedelta(hours=2),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Guaranteed loan application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset


def generate_pattern_e_geographic_cluster(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern E: Dense Geographic Cluster - High anomaly density in a tight pin code radius."""
    dataset = Dataset()
    ring_id = f"FR-E-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Geo-Cluster Anomaly #{ring_index}",
        pattern_type="GEOGRAPHIC_CLUSTER",
        description="Unusually high concentration of loan requests from a single micro-locality / pincode.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=10)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-E-{ring_index:03d}",
        pincode=f"60310{ring_index % 10}",
        city="Madurai",
        state="Tamil Nadu",
        latitude=9.9252 + (ring_index * 0.001),
        longitude=78.1198 + (ring_index * 0.001),
        created_at=base_date - timedelta(days=90)
    )
    dataset.locations.append(loc)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="LOCATION", entity_id=loc.location_id,
        role_description="Anomalous high-density geolocation", is_ground_truth=True, created_at=base_date
    ))

    dealer = Dealer(
        dealer_id=f"DLR-E-{ring_index:03d}",
        dealer_name=f"Madurai Central Motors #{ring_index}",
        dealer_code=f"DLR-E-{ring_index:03d}",
        city="Madurai",
        state="Tamil Nadu",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="LOW",
        created_at=base_date - timedelta(days=100)
    )
    dataset.dealers.append(dealer)

    num_apps = rng.randint(8, 16)
    total_exposure = 0.0

    for i in range(num_apps):
        cus_id = f"CUS-E-{ring_index:03d}-{i:02d}"
        app_id = f"APP-E-{ring_index:03d}-{i:02d}"
        dev_id = f"DEV-E-{ring_index:03d}-{i:02d}"
        mob_id = f"MOB-E-{ring_index:03d}-{i:02d}"
        acc_id = f"ACC-E-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=f"GeoApplicant{i}",
            last_name="Cluster",
            dob=date(1990 + (i % 10), (i % 12) + 1, (i * 2) % 28 + 1),
            phone_hash=_hash_str(f"+9195000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"geo.{ring_index}.{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-E-{ring_index}-{i}"),
            monthly_income=float(rng.randint(24000, 40000)),
            employment_type="SALARIED",
            created_at=base_date - timedelta(days=rng.randint(1, 7)),
            updated_at=base_date - timedelta(days=1)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Cluster resident applicant", is_ground_truth=True, created_at=base_date
        ))

        dev = Device(
            device_id=dev_id,
            device_fingerprint_hash=_hash_str(f"dev-e-hash-{ring_index}-{i}"),
            device_model="Motorola G54",
            os_version="Android 14",
            ip_address_hash=_hash_str(f"192.168.5.{i}"),
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.devices.append(dev)

        mob = MobileIdentifier(
            mobile_id=mob_id,
            phone_hash=_hash_str(f"+9195000{ring_index:03d}{i:02d}"),
            sim_operator="Vi",
            first_seen_at=cus.created_at,
            last_seen_at=base_date
        )
        dataset.mobile_identifiers.append(mob)

        acc = BankAccount(
            account_id=acc_id,
            account_number_hash=_hash_str(f"acc-e-hash-{ring_index}-{i}"),
            ifsc_code="IDIB000M021",
            bank_name="Indian Bank",
            account_type="SAVINGS",
            created_at=cus.created_at
        )
        dataset.bank_accounts.append(acc)

        amount = float(rng.randint(70, 150) * 1000)
        total_exposure += amount

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id,
            device_id=dev_id,
            mobile_id=mob_id,
            bank_account_id=acc_id,
            location_id=loc.location_id, # Shared anomalous geographic coordinate
            guarantor_customer_id=None,
            loan_type="CONSUMER_DURABLE",
            requested_amount=amount,
            tenure_months=12,
            application_status="SUBMITTED",
            created_at=cus.created_at + timedelta(hours=rng.randint(1, 8)),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Geographic burst application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset


def generate_pattern_f_mixed_ring(rng: random.Random, ring_index: int, base_date: datetime) -> Dataset:
    """Pattern F: Mixed Complex Ring - Combination of shared device, rogue dealer, and recycled mobile."""
    dataset = Dataset()
    ring_id = f"FR-F-{ring_index:03d}"
    ring = FraudRing(
        ring_id=ring_id,
        ring_name=f"Omni-Fraud Syndicate #{ring_index}",
        pattern_type="MIXED",
        description="Complex organized network utilizing shared hardware, dealer collusion, and recycled phone numbers.",
        estimated_exposure=0.0,
        created_at=base_date - timedelta(days=50)
    )
    dataset.fraud_rings.append(ring)

    loc = Location(
        location_id=f"LOC-F-{ring_index:03d}",
        pincode="560001",
        city="Bengaluru",
        state="Karnataka",
        latitude=12.9716 + (ring_index * 0.004),
        longitude=77.5946 + (ring_index * 0.004),
        created_at=base_date - timedelta(days=220)
    )
    dataset.locations.append(loc)

    dealer = Dealer(
        dealer_id=f"DLR-F-{ring_index:03d}",
        dealer_name=f"Prime Auto Hub #{ring_index}",
        dealer_code=f"DLR-MIXED-{ring_index:03d}",
        city="Bengaluru",
        state="Karnataka",
        pincode=loc.pincode,
        status="ACTIVE",
        risk_tier="HIGH",
        created_at=base_date - timedelta(days=200)
    )
    dataset.dealers.append(dealer)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="DEALER", entity_id=dealer.dealer_id,
        role_description="Syndicate anchor dealer", is_ground_truth=True, created_at=base_date
    ))

    shared_device = Device(
        device_id=f"DEV-F-{ring_index:03d}",
        device_fingerprint_hash=_hash_str(f"mixed-dev-fingerprint-{ring_index}"),
        device_model="POCO X6 Pro",
        os_version="Android 14",
        ip_address_hash=_hash_str(f"192.168.6.{ring_index}"),
        first_seen_at=base_date - timedelta(days=40),
        last_seen_at=base_date
    )
    dataset.devices.append(shared_device)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="DEVICE", entity_id=shared_device.device_id,
        role_description="Syndicate shared gateway device", is_ground_truth=True, created_at=base_date
    ))

    shared_mobile = MobileIdentifier(
        mobile_id=f"MOB-F-{ring_index:03d}",
        phone_hash=_hash_str(f"+9196000{ring_index:03d}99"),
        sim_operator="Airtel",
        first_seen_at=base_date - timedelta(days=45),
        last_seen_at=base_date
    )
    dataset.mobile_identifiers.append(shared_mobile)
    dataset.fraud_ring_members.append(FraudRingMember(
        ring_id=ring_id, entity_type="MOBILE", entity_id=shared_mobile.mobile_id,
        role_description="Syndicate recycled mobile identifier", is_ground_truth=True, created_at=base_date
    ))

    num_apps = rng.randint(10, 18)
    total_exposure = 0.0

    for i in range(num_apps):
        cus_id = f"CUS-F-{ring_index:03d}-{i:02d}"
        app_id = f"APP-F-{ring_index:03d}-{i:02d}"
        acc_id = f"ACC-F-{ring_index:03d}-{i:02d}"
        mob_id = shared_mobile.mobile_id if i % 3 == 0 else f"MOB-F-{ring_index:03d}-{i:02d}"

        cus = Customer(
            customer_id=cus_id,
            first_name=f"MixedPersona{i}",
            last_name=f"Ring{ring_index}",
            dob=date(1987 + (i % 12), (i % 12) + 1, (i * 2) % 28 + 1),
            phone_hash=shared_mobile.phone_hash if i % 3 == 0 else _hash_str(f"+9196000{ring_index:03d}{i:02d}"),
            email_hash=_hash_str(f"mixed.{ring_index}.{i}@example.com"),
            national_id_hash=_hash_str(f"NAT-F-{ring_index}-{i}"),
            monthly_income=float(rng.randint(28000, 60000)),
            employment_type="SELF_EMPLOYED",
            created_at=base_date - timedelta(days=rng.randint(5, 35)),
            updated_at=base_date - timedelta(days=2)
        )
        dataset.customers.append(cus)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="CUSTOMER", entity_id=cus_id,
            role_description="Syndicate persona identity", is_ground_truth=True, created_at=base_date
        ))

        acc = BankAccount(
            account_id=acc_id,
            account_number_hash=_hash_str(f"acc-f-hash-{ring_index}-{i}"),
            ifsc_code="PUNB0002100",
            bank_name="Punjab National Bank",
            account_type="SAVINGS",
            created_at=cus.created_at
        )
        dataset.bank_accounts.append(acc)

        amount = float(rng.randint(120, 280) * 1000)
        total_exposure += amount

        # Add non-shared mobile if needed
        if i % 3 != 0:
            mob = MobileIdentifier(
                mobile_id=mob_id,
                phone_hash=cus.phone_hash,
                sim_operator="Jio",
                first_seen_at=cus.created_at,
                last_seen_at=base_date
            )
            dataset.mobile_identifiers.append(mob)

        app = Application(
            application_id=app_id,
            customer_id=cus_id,
            dealer_id=dealer.dealer_id, # Collusive dealer
            device_id=shared_device.device_id, # Shared device
            mobile_id=mob_id,
            bank_account_id=acc_id,
            location_id=loc.location_id,
            guarantor_customer_id=None,
            loan_type=rng.choice(["TWO_WHEELER", "USED_CAR"]),
            requested_amount=amount,
            tenure_months=24,
            application_status=rng.choice(["SUBMITTED", "UNDER_REVIEW"]),
            created_at=cus.created_at + timedelta(hours=3),
            updated_at=base_date
        )
        dataset.applications.append(app)
        dataset.fraud_ring_members.append(FraudRingMember(
            ring_id=ring_id, entity_type="APPLICATION", entity_id=app_id,
            role_description="Syndicate composite loan application", is_ground_truth=True, created_at=base_date
        ))

    ring.estimated_exposure = total_exposure
    return dataset

