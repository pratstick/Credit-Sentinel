#!/usr/bin/env bash
set -euo pipefail

# Run Phase 5 checks
bash scripts/verify-phase-5.sh

# Run model inference and metric verification in ML service container
docker compose exec ml-service python3 -m unittest discover -s tests -v

# Verify live ML service REST endpoints
docker compose exec ml-service python3 -c "
import urllib.request, json
metrics_raw = urllib.request.urlopen('http://localhost:8000/api/v1/models/metrics').read().decode()
metrics = json.loads(metrics_raw)
assert metrics['model_version'] == 'v1.0', 'Invalid model version'
assert metrics['precision'] >= 0.70, f'Low precision: {metrics[\"precision\"]}'
assert metrics['recall'] >= 0.70, f'Low recall: {metrics[\"recall\"]}'
print('Live ML metrics verified:', metrics)
"

echo "Phase 6 supervised & anomaly ML models verified."
