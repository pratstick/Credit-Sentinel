#!/usr/bin/env bash
set -euo pipefail

echo "================================================================="
echo "       TVS CREDIT SENTINEL — FULL SYSTEM VERIFICATION SUITE       "
echo "================================================================="

echo ">>> [1/5] Running Phase 1 & 2 Generator Verification..."
python3 -m unittest discover -s data-generator/tests -v

echo ">>> [2/5] Running Phase 3 Neo4j Canonical Graph Tests..."
python3 -m unittest discover -s database/neo4j/tests -v

echo ">>> [3/5] Running Phase 5 & 6 ML Service Graph Features & Models..."
docker compose exec ml-service python3 -m unittest discover -s tests -v

echo ">>> [4/5] Running Phase 4 & 7 Spring Boot Backend Unit Tests..."
mvn -q -Dtest=RuleScoringEngineTests,UnifiedRiskEngineTests -f backend/pom.xml test

echo ">>> [5/5] Running End-to-End Stack & Live Killer Demo Evaluation..."
docker compose exec ml-service python3 -c "
import urllib.request, json

# 1. Check Health of All Services
assert json.loads(urllib.request.urlopen('http://backend:8080/api/v1/health').read().decode())['status'] == 'UP'
assert json.loads(urllib.request.urlopen('http://localhost:8000/health').read().decode())['status'] == 'UP'
assert urllib.request.urlopen('http://frontend:3000').status == 200

# 2. Check Dashboard Summary
summary = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/dashboard/summary').read().decode())
print(f'  • Total Applications: {summary[\"totalApplications\"]}')
print(f'  • Active Fraud Rings: {summary[\"activeFraudRings\"]}')
print(f'  • Exposure at Risk: ₹{summary[\"totalExposureAtRisk\"]:,.2f}')
assert summary['totalApplications'] >= 200
assert summary['activeFraudRings'] == 7

# 3. Check ML Model Benchmarks
ml_metrics = summary['mlMetrics']
print(f'  • ML Precision: {ml_metrics[\"precision\"]*100:.1f}% | Recall: {ml_metrics[\"recall\"]*100:.1f}% | ROC-AUC: {ml_metrics[\"roc_auc\"]:.3f}')
assert ml_metrics['precision'] >= 0.70
assert ml_metrics['recall'] >= 0.70

# 4. Trigger Killer Demo Evaluation (Rahul Kumar)
eval_req = urllib.request.Request('http://backend:8080/api/v1/applications/APP-DEMO-001/evaluate', method='POST')
eval_res = json.loads(urllib.request.urlopen(eval_req).read().decode())
print(f'  • Killer Demo (APP-DEMO-001) Decision: {eval_res[\"riskScore\"]}/100 -> {eval_res[\"riskLevel\"]} / {eval_res[\"decision\"]}')
assert eval_res['riskScore'] >= 70
assert eval_res['riskLevel'] == 'HIGH'
assert len(eval_res['humanReadableExplanations']) >= 3

# 5. Check Graph Neighborhood Subgraph
graph = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/graph/neighborhood/application/APP-DEMO-001').read().decode())
print(f'  • Subgraph Traversal: {len(graph[\"nodes\"])} entities, {len(graph[\"edges\"])} relationships')
assert len(graph['nodes']) >= 10
assert len(graph['edges']) >= 15

# 6. Check Alert Queue
alerts = json.loads(urllib.request.urlopen('http://backend:8080/api/v1/alerts').read().decode())
print(f'  • Active Triage Alerts: {len(alerts)}')
assert any(a['entityId'] == 'APP-DEMO-001' and a['severity'] == 'HIGH' for a in alerts)
"

echo "================================================================="
echo "   ✓ ALL VERIFICATION CHECKS PASSED — SENTINEL READY & HEALTHY   "
echo "================================================================="
