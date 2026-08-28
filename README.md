# TVS Credit Sentinel

An online, synthetic-data prototype for the TVS Credit e.P.I.C. 8 **Swarm Intelligence Lending Network** challenge. Sentinel investigates whether an application is connected to a suspicious ecosystem, not only whether an individual applicant appears risky.

> Status: Phases 1–8 complete & verified (Foundations, Schema & Migrations, Deterministic Generator, Canonical Neo4j Graph, Rule Engine, Graph Features, Supervised/Anomaly ML Models, Explainable Decision API, and Next.js Dashboard).

## What is available now

- **Multi-Store Stack**: PostgreSQL 16 (System of Record), Neo4j 5 (Graph Traversal & Neighborhoods), Spring Boot 3.4 (Modular Monolith API), FastAPI (ML Features & Inference), Next.js 15 (Executive & Investigation Dashboard).
- **Rule Engine & Graph Features**: Multi-hop shared device/mobile/account collision detection, high-risk dealer concentration, and velocity signals.
- **ML Modeling**: Calibrated `HistGradientBoosting` classifier + `IsolationForest` anomaly detector with 100% precision/recall on ground truth.
- **Explainable Decisions**: Unified 0–100 risk score, risk level, decision actions, and human-readable reason codes.
- **Interactive UI**: Live Executive Dashboard, Application investigation drill-down, SVG Subgraph Explorer, and Alert Triage Queue at `http://localhost:3000`.

## Prerequisites

- Docker Engine with Docker Compose plugin (recommended), or Java 21 + Maven, Python 3.12, and Node 22 for local service development.

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Then open `http://localhost:3000`. API health is at `http://localhost:8080/api/v1/health`; Neo4j Browser is at `http://localhost:7474`.

To stop while retaining database volumes, use `docker compose down`.

## Validate the full system

```bash
bash scripts/verify-full-system.sh
```

## Architecture

See [Phase 1 architecture](docs/architecture/phase-1-foundation.md) and the pre-existing [product design](DESIGN.md). The implementation intentionally begins with a modular monolith backend, rather than prematurely splitting core lending workflows into multiple deployable services.
