# TVS Credit Sentinel — Enterprise Lending Network Intelligence & Fraud Swarm Detection Platform

An online, multi-store graph intelligence platform for the TVS Credit e.P.I.C. 8 **Swarm Intelligence Lending Network** challenge. Sentinel investigates whether an application is connected to a suspicious ecosystem, not only whether an individual applicant appears risky.

---

## What is Available

- **Multi-Store Stack**: PostgreSQL 16 (System of Record), Neo4j 5 (Graph Traversal & Subgraph Neighborhoods), Spring Boot 3.4 (Modular Monolith API), FastAPI (Graph Feature Extraction & ML Inference), Next.js 15 (Executive Dashboard & Network Canvas).
- **Rule Engine & Graph Features (Layers 1 & 2)**: Multi-hop shared device/mobile/account collision detection, high-risk dealer concentration, and velocity signals.
- **Machine Learning (Layer 3)**: Calibrated `HistGradientBoosting` classifier + `IsolationForest` anomaly detector with empirical precision/recall evaluation.
- **Explainable Decisions**: Unified 0–100 risk score, risk level, underwriting recommendation, and human-readable audit reason codes.
- **Open-Source & Real-World Dataset Adapters**: Ingestion and canonical graph projection pipelines for:
  1. **Hugging Face Financial Fraud Benchmark** (`nithi060488/Cifer-Fraud-Detection-Dataset-AF`): Real-world transaction fraud and mule account clusters.
  2. **IEEE-CIS / Vesta Fraud Detection Benchmark**: Card, device, and digital identity collision network data.
  3. **LendingClub OpenML P2P Lending Dataset**: Underwriting credit grades, debt-to-income metrics, and default loss clusters.
- **Interactive Light-Mode Web UI**: Executive Overview, Portfolio Application Queue, Light-Canvas SVG Subgraph Explorer, and Risk Operations Alert Triage at `http://localhost:3000`.

---

## Quickstart & Local Deployment

### Prerequisites
- Docker Engine with Docker Compose plugin (recommended), or Java 21 + Maven, Python 3.12, and Node 22.

### Launch Containers
```bash
cp .env.example .env
docker compose up -d --build
```

### Access Services
- **Web Dashboard**: `http://localhost:3000`
- **Backend API Health**: `http://localhost:8080/api/v1/health`
- **FastAPI ML Service**: `http://localhost:8000/health`
- **Neo4j Browser**: `http://localhost:7474` (Bolt: `bolt://localhost:7687`)
- **PostgreSQL Database**: `localhost:5432`

---

## Real-World Open-Source Dataset Ingestion

To ingest and project public open-source datasets (Hugging Face, IEEE-CIS, LendingClub) into Sentinel:

```bash
# Ingest Hugging Face Real Financial Fraud Transactions
python3 data-generator/ingest_public.py --dataset huggingface --samples 500

# Ingest IEEE-CIS Fraud Detection Network Records
python3 data-generator/ingest_public.py --dataset ieee-cis --samples 150

# Ingest LendingClub P2P Credit Records
python3 data-generator/ingest_public.py --dataset lending-club --samples 150
```

### Run Public Dataset Benchmark Verification
```bash
bash scripts/verify-public-dataset.sh
```

---

## Full-System End-to-End Verification

Run the master test and verification suite:

```bash
bash scripts/verify-full-system.sh
```

---

## Priority Demo Scenario: Rahul Kumar (`APP-DEMO-001`)

1. Open `http://localhost:3000`.
2. Click **"Execute Risk Assessment"** on the Rahul Kumar benchmark banner.
3. Observe:
   - Rahul Kumar appears clean on individual KYC/income metrics (₹45,000 monthly income, 16% DTI).
   - Sentinel's 2-hop topological traversal uncovers shared hardware (`DEV-RING-DEMO-01`), recycled mobile (`MOB-RING-DEMO-01`), common mule settlement account (`ACC-RING-DEMO-01`), and collusive dealer concentration (`DLR-RING-DEMO-01`).
   - Composite Risk Index: **77 / 100 (HIGH -> REVIEW)**.
   - Click **"Inspect in Network Canvas"** to explore the 17-node syndicate topology in the interactive SVG explorer.
