# TVS Credit Sentinel — Synthetic Data Generator

This module provides a seeded, deterministic synthetic data generation engine for the **(e) Swarm Intelligence Lending Network** fraud intelligence platform.

> [!NOTE]
> All data generated is strictly synthetic; no proprietary TVS Credit customer data is used or fabricated.

## Capabilities

1. **Deterministic generation**: Given the same seed (e.g. `--seed 42`), generates identical entities, identifiers, relationship topologies, and timestamps.
2. **Realistic Indian lending domain**: Generates realistic names, cities, PIN codes (Chennai, Coimbatore, Madurai, Bengaluru, Pune, etc.), products (Two-Wheeler Loan, Used Car Loan, Consumer Durable, Tractor Loan), and hashed PII.
3. **Injected ground-truth fraud patterns**:
   - **Pattern A (Shared Device)**: Multiple unrelated borrowers sharing high-frequency device fingerprints.
   - **Pattern B (Shared Account)**: Disparate applicant identities funneling loan disbursements to common mule bank accounts.
   - **Pattern C (Rogue Dealer)**: Rogue dealer facilitating inflated ghost loan applications.
   - **Pattern D (Guarantor Nexus)**: Serial guarantor linking otherwise disconnected borrowers.
   - **Pattern E (Geographic Cluster)**: Anomalous application burst in a tight pincode radius.
   - **Pattern F (Mixed Complex Ring)**: Syndicate combining shared hardware, dealer collusion, and recycled phone numbers.
   - **Killer Demo Scenario**: Deterministic applicant "Rahul Kumar" (APP-DEMO-001) with clean direct metrics, but linked to a shared device and collusive dealer network.
4. **Strict ground-truth separation**: Ground-truth ring metadata is isolated in `fraud_rings` and `fraud_ring_members` tables to prevent target leakage in feature engineering and model inference.

## Usage

```bash
# Generate small dataset to data-generator/output/ (SQL, CSV, JSON)
python3 data-generator/generate.py --seed 42 --scale small

# Generate medium dataset to custom directory
python3 data-generator/generate.py --seed 42 --scale medium --output-dir /tmp/sentinel-seed

# Generate and directly seed PostgreSQL database
python3 data-generator/generate.py --seed 42 --scale small --db-url postgresql://sentinel:sentinel_dev_password@localhost:5432/sentinel
```

## Running Tests

```bash
python3 -m unittest discover -s data-generator/tests -v
```
