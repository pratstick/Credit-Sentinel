#!/usr/bin/env bash
set -euo pipefail

# Run offline data generator & Neo4j tests
python3 -m unittest discover -s data-generator/tests -v
python3 -m unittest discover -s database/neo4j/tests -v

# Run ML Service feature engineering tests in container
docker compose exec ml-service python3 -m unittest discover -s tests -v

echo "Phase 5 graph feature engineering checks passed."
