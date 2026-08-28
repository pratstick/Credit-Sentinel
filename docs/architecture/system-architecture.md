# TVS Credit Sentinel — System Architecture & Technical Specification

## 1. Architectural Philosophy: Multi-Store Defense in Depth

Modern retail lending syndicates do not attack lenders through simple individual profile falsification; rather, they orchestrate coordinated, multi-entity fraud rings that share devices, recycled mobile numbers, mule bank accounts, and compromised dealer channels while presenting clean credit bureau and income profiles.

**TVS Credit Sentinel** solves this through a **Multi-Store Modular Monolith Architecture** coupled with a **3-Layer Hybrid Risk Decision Engine**.

```text
                               ┌──────────────────────────┐
                               │   Next.js 15 Dashboard   │
                               │  (Port 3000 / React 19)  │
                               └────────────┬─────────────┘
                                            │ HTTP / JSON
                                            v
                               ┌──────────────────────────┐
                               │  Spring Boot 3.4 API     │
                               │  (Java 21 / Port 8080)   │
                               └──────┬───────┬───────┬───┘
                                      │       │       │
             ┌────────────────────────┘       │       └────────────────────────┐
             │ JDBC                           │ Bolt                           │ HTTP (REST)
             v                                v                                v
┌─────────────────────────┐     ┌─────────────────────────┐     ┌─────────────────────────┐
│   PostgreSQL 16         │     │      Neo4j 5 Graph      │     │   FastAPI ML Engine     │
│       (Port 5432)       │     │   (Port 7474 / 7687)    │     │       (Port 8000)       │
│  System of Record for   │     │  Subgraphs, Adjacency,  │     │ Feature Extraction &    │
│  Applications & Audits  │     │  Multi-Hop Traversals   │     │ Hybrid Model Inference  │
└─────────────────────────┘     └─────────────────────────┘     └─────────────────────────┘
```

---

## 2. Multi-Store Data Modeling

### 2.1 PostgreSQL (Transactional System of Record)
- **Engine**: PostgreSQL 16 managed via Flyway schema migrations (`V1__initial_schema.sql`).
- **Core Entities**:
  - `applications`: Loan application lifecycle, requested loan amounts, tenures, status, and decisions.
  - `customers`: Salaried/self-employed profile records, income, DOB, gender, PAN hash, Aadhaar hash.
  - `devices`, `mobile_identifiers`, `bank_accounts`, `dealers`, `locations`: Entity registries with SHA-256 fingerprint hashes.
  - `risk_decisions`: Immutable decision audit records storing composite risk scores, level, action, model versions, and full raw JSON factor breakdowns.
  - `alerts`: Actionable investigator triage queue records with priority, assignment, and status.
  - `fraud_rings` & `fraud_ring_members`: Ground-truth benchmark registries isolated from application runtime queries to prevent data leakage.

### 2.2 Neo4j (Canonical Relationship Graph)
- **Engine**: Neo4j 5 Community with native Cypher indexing and constraints.
- **Node Labels**: `Customer`, `Application`, `Device`, `Mobile`, `BankAccount`, `Dealer`, `Location`.
- **Relationship Types**:
  - `(:Customer)-[:SUBMITTED]->(:Application)`
  - `(:Application)-[:USES_DEVICE]->(:Device)`
  - `(:Application)-[:OWNS_MOBILE]->(:Mobile)`
  - `(:Application)-[:DISBURSED_TO]->(:BankAccount)`
  - `(:Application)-[:FACILITATED_BY]->(:Dealer)`
  - `(:Application)-[:LOCATED_AT]->(:Location)`
  - `(:Customer)-[:GUARANTOR_FOR]->(:Customer)`

---

## 3. The 3-Layer Risk Decision Engine

```text
                              ┌────────────────────────────────────────┐
                              │ Incoming Loan Application (e.g. Rahul) │
                              └───────────────────┬────────────────────┘
                                                  │
                ┌─────────────────────────────────┼────────────────────────────────┐
                │                                 │                                │
                v                                 v                                v
    ┌───────────────────────┐         ┌───────────────────────┐        ┌───────────────────────┐
    │  Layer 1: Rule Engine │         │  Layer 2: Graph Topo  │        │ Layer 3: ML Pipeline  │
    │  • Shared Device (+26)│         │  • Degree Centrality  │        │  • HistGradBoosting   │
    │  • Shared Mobile (+18)│         │  • Component Size     │        │  • IsolationForest    │
    │  • Shared Bank (+18)  │         │  • Ego Network Density│        │  • Calibrated Prob.   │
    │  • Rogue Dealer (+15) │         │  • Network Risk Index │        │  • Anomaly Detector   │
    └───────────┬───────────┘         └───────────┬───────────┘        └───────────┬───────────┘
                │                                 │                                │
                └─────────────────────────────────┼────────────────────────────────┘
                                                  │
                                                  v
                              ┌────────────────────────────────────────┐
                              │        Unified Risk Aggregator         │
                              │   Composite Score = 0.50*R + 0.50*ML   │
                              │   (Score: 0-100 · HIGH/MED/LOW · DEC)  │
                              └───────────────────┬────────────────────┘
                                                  │
                                                  v
                              ┌────────────────────────────────────────┐
                              │  Persist Audit & Trigger Alert Entity  │
                              │  (Human-Readable Explanations Emitted) │
                              └────────────────────────────────────────┘
```

### Layer 1: Configurable Heuristic Rule Engine
Evaluates immediate and 2-hop topological collisions against configurable risk thresholds:
- **`SHARED_DEVICE`** (Threshold: $\ge 3$, Contribution: $+26$ pts)
- **`SHARED_MOBILE`** (Threshold: $\ge 3$, Contribution: $+18$ pts)
- **`SHARED_BANK_ACCOUNT`** (Threshold: $\ge 3$, Contribution: $+18$ pts)
- **`HIGH_RISK_DEALER`** (Threshold: $\ge 1$, Contribution: $+15$ pts)
- **`SERIAL_GUARANTOR`** (Threshold: $\ge 2$, Contribution: $+10$ pts)
- **`APPLICATION_VELOCITY`** (Threshold: $\ge 3$, Contribution: $+6$ pts)

### Layer 2: Graph Feature Extraction
Computes numerical topological descriptors using in-memory NetworkX projection:
- **Degree Centrality**: $\frac{\text{deg}(v)}{|V| - 1}$
- **Connected Component Size**: $|C_v|$
- **Ego Graph Density**: $\frac{2 |E_{\text{ego}}|}{|V_{\text{ego}}|(|V_{\text{ego}}| - 1)}$
- **Network Risk Index**: Weighted multi-factor graph risk formulation.

### Layer 3: Supervised & Anomaly ML Models
- **Supervised Classifier**: `HistGradientBoostingClassifier` trained on multi-hop graph features.
- **Unsupervised Anomaly Detector**: `IsolationForest` detecting topological structural outliers.
- **Calibrated Scoring**: $S_{\text{ML}} = 100 \times [0.70 \cdot P_{\text{fraud}} + 0.20 \cdot \text{NRI} + 0.10 \cdot S_{\text{anomaly}}]$.

---

## 4. Human Explainability & Regulatory Compliance

Sentinel ensures full compliance with lending transparency standards by translating graph signals and ML contributions into explicit, human-readable reason codes:
- *"Device is shared with 5 other loan applications (Observed: 5, Impact: +26 pts)"*
- *"Mobile identifier is recycled across 5 applications (Observed: 5, Impact: +18 pts)"*
- *"Disbursement bank account linked to 5 other applications - mule pattern (Observed: 5, Impact: +18 pts)"*
- *"Dealer has configured high-risk tier in syndicate registry (Observed: 1, Impact: +15 pts)"*
- *"ML Hybrid Classifier detected high-risk syndicate pattern (77% fraud probability)"*
