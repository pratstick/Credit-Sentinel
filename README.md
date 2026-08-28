# TVS Credit Sentinel

An online, synthetic-data prototype for the TVS Credit e.P.I.C. 8 **Swarm Intelligence Lending Network** challenge. Sentinel investigates whether an application is connected to a suspicious ecosystem, not only whether an individual applicant appears risky.

> Status: Phase 4 configurable rule engine complete. No production data, model accuracy, latency, financial-savings, or scale claims are made.

## What is available now

- Docker Compose infrastructure: PostgreSQL 16, Neo4j 5, Spring Boot API, FastAPI analytics boundary, and Next.js dashboard shell.
- API health endpoint: `GET /api/v1/health`.
- ML health endpoint: `GET /health` on port 8000.
- A small responsive dashboard landing page at port 3000.
- Deterministic Phase 2 generator and Phase 3 Neo4j graph projection, including multi-hop verification.
- Graph-backed configurable rule evaluation: `POST /api/v1/applications/{applicationId}/rule-evaluation`.

## Prerequisites

- Docker Engine with Docker Compose plugin (recommended), or Java 21 + Maven, Python 3.12, and Node 22 for local service development.

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Then open `http://localhost:3000`. API health is at `http://localhost:8080/api/v1/health`; Neo4j Browser is at `http://localhost:7474`.

To stop while retaining database volumes, use `docker compose down`.

## Validate the foundation

```bash
bash scripts/verify-foundation.sh
```

When Docker is available, additionally run `docker compose config` and `docker compose up --build`.

To verify the full implemented pipeline through Phase 4:

```bash
bash scripts/verify-phase-4.sh
```

## Delivery plan

1. **Foundations (complete):** runnable containers and service boundaries.
2. **Synthetic data:** deterministic customers, applications, identifiers, payments, fraud rings, PostgreSQL migrations.
3. **Graph ingestion:** canonical Neo4j nodes, relationships, constraints, and imports.
4. **Risk core:** configurable rules, graph features, baseline anomaly/supervised models, explainable decision persistence.
5. **Investigation APIs and UI:** application, alert, ring, and 1–3-hop graph views.
6. **Hardening:** event abstraction, evaluation metrics, latency measurements, demo scenario, and failure handling.

## Architecture

See [Phase 1 architecture](docs/architecture/phase-1-foundation.md) and the pre-existing [product design](DESIGN.md). The implementation intentionally begins with a modular monolith backend, rather than prematurely splitting core lending workflows into multiple deployable services.
