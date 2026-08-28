#!/usr/bin/env bash
set -euo pipefail

bash scripts/verify-phase-3.sh
mvn -q -f backend/pom.xml test
echo "Phase 4 rule-engine checks passed."
