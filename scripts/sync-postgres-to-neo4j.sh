#!/usr/bin/env bash
set -euo pipefail

# PostgreSQL is the source of truth; Neo4j is rebuilt/upserted from it.
# Use --json DATASET for a generator-only smoke test, or --db-url URL for the
# deployed transactional database.
usage() { echo "Usage: $0 (--db-url POSTGRES_URL | --json DATASET_JSON) [--output CYPHER_FILE]" >&2; exit 2; }
source_kind=""; source_value=""; output="/tmp/sentinel-graph-import.cypher"
while (($#)); do
  case "$1" in
    --db-url|--json) source_kind="$1"; source_value="${2:-}"; shift 2 ;;
    --output) output="${2:-}"; shift 2 ;;
    *) usage ;;
  esac
done
[[ -n "$source_kind" && -n "$source_value" ]] || usage

python3 database/neo4j/generate_graph_import.py "$source_kind" "$source_value" --output "$output"
docker compose exec -T neo4j cypher-shell -a "${NEO4J_URI:-bolt://localhost:7687}" -u neo4j -p "${NEO4J_PASSWORD:-sentinel_dev_password}" -f /dev/stdin < database/neo4j/schema.cypher
docker compose exec -T neo4j cypher-shell -a "${NEO4J_URI:-bolt://localhost:7687}" -u neo4j -p "${NEO4J_PASSWORD:-sentinel_dev_password}" -f /dev/stdin < "$output"
echo "Neo4j graph synchronization complete."
