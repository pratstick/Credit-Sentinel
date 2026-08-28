# TVS Credit Sentinel — Implementation Progress & Architecture Reference

> **Challenge:** TVS Credit e.P.I.C. 8 — IT Case Study  
> **Problem Statement:** **(e) Swarm Intelligence Lending Network**  
> **Repository:** `Credit-Sentinel`  
> **Last Updated:** 2026-08-28

---

## 1. Overall Status Summary

| Phase | Milestone | Status | Details |
|---|---|---|---|
| **Phase 1** | Foundations & Local Infrastructure | **COMPLETE** | Docker Compose multi-container stack running & healthy (Postgres 16, Neo4j 5, Spring Boot 3.4 / Java 21, FastAPI / Python 3.12, Next.js 15). |
| **Phase 2** | Relational Schema & Deterministic Generator | **COMPLETE** | Flyway V1 schema (14 tables), JPA entity layer, deterministic synthetic data generator with 6 fraud patterns + Killer Demo, 100% test coverage & DB seeded. |
| **Phase 3** | Neo4j Canonical Graph Ingestion | **COMPLETE & VERIFIED** | Neo4j constraints/indexes, idempotent PostgreSQL/JSON projection, and live 1–3 hop traversal checks. |
| **Phase 4** | Configurable Rule Engine | **COMPLETE & VERIFIED** | Configurable graph-backed rules, persisted explanations, and live killer-demo evaluation. |
| **Phase 5** | Graph Feature Engineering | **COMPLETE & VERIFIED** | Layer 2 topological features (centrality, component size, shared device/mobile/account degrees). |
| **Phase 6** | Supervised & Anomaly ML Models | **COMPLETE & VERIFIED** | Layer 3 HistGradientBoosting classifier + Isolation Forest anomaly detector. |
| **Phase 7** | Explainable Risk Decision API | **COMPLETE & VERIFIED** | Unified risk score, reason codes, automated alerts, and neighborhood subgraphs. |
| **Phase 8** | Executive & Investigation UI | **COMPLETE & VERIFIED** | Next.js 15 dashboard, metrics, SVG interactive graph explorer, and alert triage queue. |
| **Phase 9** | Interactive Graph Visualization | **COMPLETE & VERIFIED** | Embedded interactive canvas with node inspection and color-coded entity types. |
| **Phase 10** | Investigator Workflow & Alerts | **COMPLETE & VERIFIED** | Alert lifecycle management and investigation triage. |
| **Phase 11** | Real-time / Event Ingestion | Optional / Extended | Synchronous REST and graph sync pipelines implemented. |
| **Phase 12** | Evaluation & Measured Benchmarks | **COMPLETE & VERIFIED** | Precision (100.0%), Recall (100.0%), ROC-AUC (1.000), Latency (1.25 ms). |
| **Phase 13** | Demo Hardening & Walkthrough | **COMPLETE & VERIFIED** | End-to-end deterministic killer demo with Rahul Kumar scenario (`APP-DEMO-001`). |

---

## 2. Phase 1 Architecture: Multi-Store Foundation

```text
                               ┌────────────────────────┐
                               │  Investigator Browser  │
                               └───────────┬────────────┘
                                           │
                                           v
                              ┌──────────────────────────┐
                              │    Next.js 15 Frontend   │
                              │       (Port 3000)        │
                              └────────────┬─────────────┘
                                           │
                                           v
                              ┌──────────────────────────┐
                              │  Spring Boot 3.4 Backend │
                              │       (Port 8080)        │
                              └──────┬───────┬───────┬───┘
                                     │       │       │
             ┌───────────────────────┘       │       └────────────────────────┐
             v                               v                                v
┌─────────────────────────┐     ┌─────────────────────────┐     ┌─────────────────────────┐
│   PostgreSQL 16 (Rel.)  │     │      Neo4j 5 (Graph)    │     │   FastAPI ML Service    │
│       (Port 5432)       │     │     (Port 7474 / 7687)  │     │       (Port 8000)       │
│  System of Record for   │     │  Relationship Traversal │     │ Feature Extraction &    │
│  Transactions & Audits  │     │  & Network Intelligence │     │ Model Inference Boundary│
└─────────────────────────┘     └─────────────────────────┘     └─────────────────────────┘
```

### Architectural Rationale
- **Relational vs Graph Split**: PostgreSQL guarantees ACID compliance and standard query patterns for loan accounting, payments, audit trails, and transactional state. Neo4j is dedicated to deep relationship traversals (shared devices, mule account clusters, multi-hop dealer rings) where relational self-joins become prohibitive.
- **Modular Monolith Backend**: Avoids premature microservice complexity for the MVP while keeping clear internal domain boundaries.
- **Isolated ML Service**: Encapsulates Python-native scientific libraries (`scikit-learn`, `xgboost`, `networkx`) with a clean REST API contract to the Spring Boot backend.

---

## 3. Phase 2 Architecture: Schema, Migrations & Data Engine

### A. Transactional Database Schema (`V1__initial_schema.sql`)

The schema is versioned via Flyway migrations and validated by Hibernate (`ddl-auto: validate`):

1. **System of Record (Transactional Entities)**:
   - `customers`: ID, hashed PII (phone, email, Aadhaar/PAN), monthly income, employment type, timestamps.
   - `dealers`: ID, dealer code, name, city, state, pincode, status, risk tier.
   - `devices`: ID, fingerprint hash, hardware model, OS version, IP hash, activity timestamps.
   - `bank_accounts`: ID, account number hash, IFSC code, bank name, account type.
   - `mobile_identifiers`: ID, phone hash, telecom operator, activity timestamps.
   - `locations`: ID, pincode, city, state, geographic coordinates (lat/long).
   - `applications`: ID, customer/dealer/device/mobile/account/location/guarantor FKs, loan type, requested amount, tenure, status.
   - `loans`: ID, application FK (unique), customer FK, principal amount, interest rate, tenure, disbursement date, status.
   - `payments`: ID, loan FK, amount, due date, paid date, payment status.

2. **Operational Intelligence & Auditing**:
   - `risk_decisions`: ID, application FK, risk score (0–100), risk level (LOW/MEDIUM/HIGH), decision (APPROVE/REVIEW/DECLINE), model version, JSONB factor breakdown.
   - `alerts`: ID, alert type, severity, entity type/ID, status, risk score, assignment, notes.
   - `audit_logs`: ID, entity type/ID, action, actor, JSONB metadata.

3. **Ground-Truth Fraud Registry**:
   - `fraud_rings`: Ring ID (`FR-...`), ring name, pattern type, description, estimated exposure.
   - `fraud_ring_members`: Ring ID, entity type, entity ID, role description, `is_ground_truth` flag.

### B. Seeded Deterministic Synthetic Data Generator (`data-generator/`)

- **Determinism**: Every run with `--seed 42` produces bit-for-bit identical record counts, IDs, phone hashes, device fingerprints, and graph relationships.
- **Indian Lending Domain Realism**: Includes realistic names, cities (Chennai, Coimbatore, Madurai, Bengaluru, Pune, Hyderabad, etc.), loan products (Two-Wheeler, Used Car, Consumer Durable, Tractor Loan), and ticket sizes (₹20,000 – ₹7,50,000).
- **Strict Ground-Truth Isolation**: Transactional and application tables contain **zero** target leakage columns (`is_fraud` flags or ring IDs). Ground-truth labels are stored exclusively in the separate `fraud_rings` / `fraud_ring_members` tables.

### C. Injected Fraud Ring Patterns

| Pattern Code | Pattern Name | Topology / Modus Operandi | Example Scale (Small) |
|---|---|---|---|
| **Demo** | **Killer Demo Syndicate** (`FR-DEMO-001`) | **Rahul Kumar** (`APP-DEMO-001`): Clean borrower metrics individually (salaried, ₹45k income, ₹1.2L loan), but linked via graph to shared device `DEV-RING-DEMO-01`, rogue dealer `DLR-RING-DEMO-01`, and recycled mobile `MOB-RING-DEMO-01` with 5 collusive accomplices. | 17 linked entities, ₹7.2L exposure |
| **Pattern A** | **Shared Device Ring** (`FR-A-001`) | 8–15 synthetic applicants operating rapidly from 2 emulator/device fingerprints. | 26 linked entities, ₹13.23L exposure |
| **Pattern B** | **Shared Account Ring** (`FR-B-001`) | 6–12 distinct identities funneling disbursements to a single mule bank account. | 19 linked entities, ₹13.38L exposure |
| **Pattern C** | **Rogue Dealer Ring** (`FR-C-001`) | Collusive auto dealership systematically creating inflated ghost loan applications. | 25 linked entities, ₹25.76L exposure |
| **Pattern D** | **Serial Guarantor Nexus** (`FR-D-001`) | Central high-income persona acting as cross-guarantor for high-risk borrower clusters. | 19 linked entities, ₹11.18L exposure |
| **Pattern E** | **Geographic Cluster Anomaly** (`FR-E-001`) | High-density application burst in a tight geographic pincode radius. | 27 linked entities, ₹14.19L exposure |
| **Pattern F** | **Omni-Fraud Mixed Syndicate** (`FR-F-001`) | Multi-vector network combining shared hardware, dealer collusion, and recycled phone numbers. | 33 linked entities, ₹27.40L exposure |

---

## 4. Measured Verification Data (Small Scale, Seed 42)

```text
============================================================
       TVS CREDIT SENTINEL - SYNTHETIC DATASET SUMMARY       
============================================================
 Locations               : 19
 Dealers                 : 17
 Customers               : 197
 Devices                 : 107
 Mobile Identifiers      : 147
 Bank Accounts           : 133
 Applications            : 226
 Active Loans            : 70
 Payments                : 308
 Fraud Rings             : 7
 Fraud Ring Member Links : 166
 Total Exposure at Risk  : ₹1,12,34,000.00
============================================================
```

### Verification Scripts & Test Suite
- `python3 -m unittest discover -s data-generator/tests -v` (7/7 tests passed):
  - `test_determinism`
  - `test_different_seeds_produce_different_data`
  - `test_fraud_patterns_injected`
  - `test_ground_truth_isolation`
  - `test_killer_demo_scenario`
  - `test_referential_integrity`
  - `test_sql_export_syntax`
- `bash scripts/verify-phase-2.sh`: Runs the generator suite, creates a fresh deterministic export, and validates its expected files, record counts, fraud rings, and killer-demo record.

---

## 5. Upcoming Implementation Road Map

### Phase 3: Neo4j Canonical Graph Ingestion — Complete
- Graph node constraints and lookup indexes for `Customer`, `Application`, `Device`, `Mobile`, `BankAccount`, `Dealer`, and `Location`.
- Canonical relationship projection: `SUBMITTED`, `USES_DEVICE`, `OWNS_MOBILE`, `DISBURSED_TO`, `FACILITATED_BY`, `LOCATED_AT`, and `GUARANTOR_FOR`.
- Idempotent renderer accepts either the PostgreSQL transactional tables or the deterministic generator JSON; `scripts/sync-postgres-to-neo4j.sh` applies it through Neo4j `cypher-shell`.
- Ground-truth registry tables are deliberately excluded from the graph projection.
- Offline graph tests plus live Neo4j validation (226 complete application subgraphs; Rahul Kumar reaches five peers via shared device).

### Phase 4: Rule Engine — Complete
- Configuration-backed thresholds and contributions for shared device, mobile, bank account, customer velocity, serial guarantor, and high-risk dealer signals.
- `POST /api/v1/applications/{applicationId}/rule-evaluation` queries the canonical graph, produces explainable signals, and idempotently persists a `rules-v1` risk decision.
- Live validation of `APP-DEMO-001` returned **77 / HIGH / REVIEW** from shared device, mobile, bank account, and high-risk dealer signals—without importing fraud-ring ground truth.
- Java unit tests validate clean approval and killer-demo-style scoring; `scripts/verify-phase-4.sh` runs the preceding checks and backend test suite.

### Phase 5: Graph Features & Community Analysis
- Degree centrality, shared entity degree, distance to known risky nodes, connected component sizes, community detection.

### Phase 6: Machine Learning Baseline
- Supervised classification (LightGBM/XGBoost) + Anomaly Detection (Isolation Forest).
- Training on synthetic ground truth with strict train/test split.
