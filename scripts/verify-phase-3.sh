#!/usr/bin/env bash
set -euo pipefail

bash scripts/verify-phase-2.sh
python3 -m unittest discover -s database/neo4j/tests -v
python3 database/neo4j/generate_graph_import.py --json data-generator/output/dataset.json --output /tmp/sentinel-graph-import.cypher
grep -q 'MERGE (node:Customer' /tmp/sentinel-graph-import.cypher
grep -q 'MERGE (guarantor)-\[:GUARANTOR_FOR\]->(customer);' /tmp/sentinel-graph-import.cypher
echo "Phase 3 offline graph checks passed."
