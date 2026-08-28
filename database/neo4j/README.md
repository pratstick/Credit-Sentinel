# Neo4j graph scripts

Phase 3 treats PostgreSQL as the transactional system of record and Neo4j as an
idempotent canonical projection for relationship traversal. The projection contains
`Customer`, `Application`, `Device`, `Mobile`, `BankAccount`, `Dealer`, and
`Location` nodes. It deliberately excludes `fraud_rings` and
`fraud_ring_members`, which remain isolated ground truth.

Apply the schema and synchronize from PostgreSQL:

```bash
bash scripts/sync-postgres-to-neo4j.sh \
  --db-url postgresql://sentinel:sentinel_dev_password@localhost:5432/sentinel
```

For a generator-only smoke test, use its checked-in JSON export:

```bash
bash scripts/sync-postgres-to-neo4j.sh --json data-generator/output/dataset.json
```

`schema.cypher` holds the Neo4j 5 constraints and indexes. `graph_queries.cypher`
contains read-only node-count, completeness, and killer-demo multi-hop checks.
