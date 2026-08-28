# Phase 1 foundation

```text
Browser -> Next.js dashboard -> Spring Boot API -> PostgreSQL (system of record)
                                            \\-> Neo4j (relationship analysis)
                                            \\-> FastAPI (future ML/features)
```

PostgreSQL and Neo4j are deliberately separate: transactional truth and relationship traversal have different access patterns. The API remains a modular monolith for the MVP. The ML service has only a health boundary in this phase; it does not claim scoring capability before the feature and evaluation pipeline exists.

## Deferred decisions

- Schema and migrations: Phase 2
- Graph canonical model and ingestion: Phase 3
- Rules, features, models, decisions, and alerts: Phases 4–7
- Dashboard data views and graph interaction: Phases 8–10
- Event abstraction: Phase 11, after synchronous correctness is demonstrated
