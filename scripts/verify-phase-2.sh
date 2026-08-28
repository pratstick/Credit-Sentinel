#!/usr/bin/env bash
set -euo pipefail

python3 -m unittest discover -s data-generator/tests -v

phase2_output="$(mktemp -d)"
trap 'rm -rf "$phase2_output"' EXIT
python3 data-generator/generate.py --seed 42 --scale small --output-dir "$phase2_output" --format all

for file in seed_data.sql dataset.json csv/customers.csv csv/applications.csv csv/fraud_rings.csv csv/fraud_ring_members.csv; do
  test -s "$phase2_output/$file" || { echo "Missing Phase 2 export: $file" >&2; exit 1; }
done
python3 - "$phase2_output/dataset.json" <<'PY'
import json
import sys

dataset = json.load(open(sys.argv[1], encoding="utf-8"))
assert len(dataset["applications"]) == 226
assert any(item["application_id"] == "APP-DEMO-001" for item in dataset["applications"])
assert len(dataset["fraud_rings"]) == 7
print("Phase 2 dataset export checks passed.")
PY
