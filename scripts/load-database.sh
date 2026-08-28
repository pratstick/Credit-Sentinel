#!/usr/bin/env bash
set -euo pipefail

SCALE="${1:-medium}"
SEED="${2:-42}"

echo "================================================================="
echo "        TVS CREDIT SENTINEL — DATABASE SEED & INGESTION          "
echo "================================================================="
echo "[*] Generating synthetic dataset (Scale: ${SCALE}, Seed: ${SEED})..."
python3 data-generator/generate.py --seed "${SEED}" --scale "${SCALE}" --format all

echo "[*] Ingesting relational tables into PostgreSQL (sentinel)..."
docker compose exec -T postgres psql -U sentinel -d sentinel < data-generator/output/seed_data.sql

echo "[*] Synchronizing canonical graph entities & relationships into Neo4j..."
bash scripts/sync-postgres-to-neo4j.sh --json data-generator/output/dataset.json

echo "================================================================="
echo "                   DATABASE INGESTION COMPLETE                   "
echo "================================================================="
docker compose exec -T postgres psql -U sentinel -d sentinel -c "
SELECT 'applications' AS table_name, COUNT(*) FROM applications
UNION ALL SELECT 'customers', COUNT(*) FROM customers
UNION ALL SELECT 'devices', COUNT(*) FROM devices
UNION ALL SELECT 'bank_accounts', COUNT(*) FROM bank_accounts
UNION ALL SELECT 'mobile_identifiers', COUNT(*) FROM mobile_identifiers
UNION ALL SELECT 'dealers', COUNT(*) FROM dealers
UNION ALL SELECT 'locations', COUNT(*) FROM locations
UNION ALL SELECT 'loans', COUNT(*) FROM loans
UNION ALL SELECT 'payments', COUNT(*) FROM payments
UNION ALL SELECT 'fraud_rings', COUNT(*) FROM fraud_rings
UNION ALL SELECT 'fraud_ring_members', COUNT(*) FROM fraud_ring_members;
"
