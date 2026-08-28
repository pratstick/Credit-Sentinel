#!/usr/bin/env bash
set -euo pipefail

required_files=(
  .env.example docker-compose.yml README.md
  backend/pom.xml backend/Dockerfile backend/src/main/java/com/tvs/sentinel/SentinelApplication.java
  ml-service/requirements.txt ml-service/app/main.py
  frontend/package.json frontend/app/page.tsx
)
for file in "${required_files[@]}"; do
  test -f "$file" || { echo "Missing required file: $file" >&2; exit 1; }
done
python3 -m unittest discover -s ml-service/tests -v
python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET

ET.parse("backend/pom.xml")
compose = Path("docker-compose.yml").read_text()
for service in ("postgres:", "neo4j:", "backend:", "ml-service:", "frontend:"):
    assert service in compose, f"missing compose service {service}"
print("Foundation structure checks passed.")
PY
