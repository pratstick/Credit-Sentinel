"""FastAPI REST Service for TVS Credit Sentinel Graph Features & ML Inference."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Dict, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.features import ApplicationInput, GraphFeatures, extract_features
from app.graph_engine import LendingGraphEngine
from app.models import ModelEvaluationMetrics, ModelScoreResult, pipeline


app = FastAPI(
    title="TVS Credit Sentinel ML & Graph Intelligence Service",
    description="Provides real-time topological feature extraction, supervised fraud classification, and anomaly scoring.",
    version="1.0.0",
)

# Global in-memory graph engine instance
graph_engine = LendingGraphEngine()


class GraphSyncPayload(BaseModel):
    """Payload for syncing applications/dealers to the in-memory graph."""
    dealers: List[Dict[str, Any]] = []
    applications: List[Dict[str, Any]] = []


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    return {
        "service": "sentinel-ml-service",
        "status": "UP",
        "timestamp": datetime.now(UTC).isoformat(),
    }


@app.post("/api/v1/graph/sync")
def sync_graph(payload: GraphSyncPayload) -> dict[str, Any]:
    """Sync applications and dealers into graph engine."""
    for dealer in payload.dealers:
        graph_engine.register_dealer(dealer["dealer_id"], dealer.get("risk_tier", "LOW"))

    for app_item in payload.applications:
        graph_engine.add_application_subgraph(
            application_id=app_item["application_id"],
            customer_id=app_item["customer_id"],
            device_id=app_item.get("device_id"),
            mobile_id=app_item.get("mobile_id"),
            bank_account_id=app_item.get("bank_account_id"),
            dealer_id=app_item.get("dealer_id"),
            dealer_risk_tier=app_item.get("dealer_risk_tier"),
            location_id=app_item.get("location_id"),
            guarantor_customer_id=app_item.get("guarantor_customer_id"),
            created_at=app_item.get("created_at"),
        )

    return {
        "status": "SUCCESS",
        "total_nodes": graph_engine.graph.number_of_nodes(),
        "total_edges": graph_engine.graph.number_of_edges(),
    }


@app.post("/api/v1/features/extract", response_model=GraphFeatures)
def extract_application_features(app_input: ApplicationInput) -> GraphFeatures:
    """Extract topological and graph-derived features for a given application."""
    # Ensure current application is in graph engine
    graph_engine.add_application_subgraph(
        application_id=app_input.application_id,
        customer_id=app_input.customer_id,
        device_id=app_input.device_id,
        mobile_id=app_input.mobile_id,
        bank_account_id=app_input.bank_account_id,
        dealer_id=app_input.dealer_id,
        dealer_risk_tier=app_input.dealer_risk_tier,
        location_id=app_input.location_id,
        guarantor_customer_id=app_input.guarantor_customer_id,
        created_at=app_input.created_at,
    )

    metrics = graph_engine.extract_topological_metrics(app_input.application_id)
    features = extract_features(app_input, metrics)
    return features


@app.post("/api/v1/models/score", response_model=ModelScoreResult)
def score_application(features: GraphFeatures) -> ModelScoreResult:
    """Run supervised classification and anomaly detection against extracted features."""
    return pipeline.score(features)


@app.get("/api/v1/models/metrics", response_model=ModelEvaluationMetrics)
def get_model_metrics() -> ModelEvaluationMetrics:
    """Retrieve measured model accuracy and evaluation benchmarks."""
    if not pipeline.metrics:
        raise HTTPException(status_code=503, detail="Model metrics not yet available.")
    return pipeline.metrics
