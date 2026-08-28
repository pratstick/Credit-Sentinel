#!/usr/bin/env bash
set -euo pipefail

# Run Phase 6 checks
bash scripts/verify-phase-6.sh

# Run backend unit tests
mvn -q -Dtest=RuleScoringEngineTests,UnifiedRiskEngineTests -f backend/pom.xml test

# Run live integration check across Spring Boot, Neo4j, PostgreSQL, and FastAPI ML service
docker compose exec ml-service python3 -c "
import urllib.request, json

# Check dashboard summary
summary = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/dashboard/summary').read().decode())
assert summary['totalApplications'] >= 200, f'Expected >=200 applications, got {summary[\"totalApplications\"]}'
assert summary['activeFraudRings'] == 7, f'Expected 7 fraud rings, got {summary[\"activeFraudRings\"]}'

# Check Rahul Kumar killer demo evaluation
eval_req = urllib.request.Request('http://backend:8080/api/v1/applications/APP-DEMO-001/evaluate', method='POST')
eval_res = json.loads(urllib.request.urlopen(eval_req).read().decode())
assert eval_res['riskScore'] >= 70, f'Expected HIGH risk score for demo, got {eval_res[\"riskScore\"]}'
assert eval_res['riskLevel'] == 'HIGH', f'Expected HIGH risk level, got {eval_res[\"riskLevel\"]}'
assert len(eval_res['ruleSignals']) >= 3, 'Expected multi-vector rule signals'
assert len(eval_res['humanReadableExplanations']) >= 3, 'Expected human readable explanations'

# Check graph neighborhood
graph_res = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/graph/neighborhood/application/APP-DEMO-001').read().decode())
assert len(graph_res['nodes']) >= 10, f'Expected >=10 neighborhood nodes, got {len(graph_res[\"nodes\"])}'
assert len(graph_res['edges']) >= 15, f'Expected >=15 neighborhood edges, got {len(graph_res[\"edges\"])}'

# Check alert generation
alerts = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/alerts').read().decode())
assert any(a['entityId'] == 'APP-DEMO-001' and a['severity'] == 'HIGH' for a in alerts), 'Expected HIGH alert for APP-DEMO-001'

print('Phase 7 integration assertions passed.')
"

echo "Phase 7 explainable risk decision API & unified engine verified."
