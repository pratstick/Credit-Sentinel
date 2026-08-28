"""Graph and application feature schemas and extraction pipeline."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ApplicationInput(BaseModel):
    """Input payload representing an application and its associated entity graph connections."""
    application_id: str
    customer_id: str
    loan_type: str = "Two-Wheeler"
    requested_amount: float = 100000.0
    tenure_months: int = 24
    monthly_income: float = 45000.0
    employment_type: str = "SALARIED"
    device_id: Optional[str] = None
    mobile_id: Optional[str] = None
    bank_account_id: Optional[str] = None
    dealer_id: Optional[str] = None
    dealer_risk_tier: Optional[str] = "LOW"
    location_id: Optional[str] = None
    guarantor_customer_id: Optional[str] = None
    created_at: Optional[str] = None


class GraphFeatures(BaseModel):
    """Calculated topological and network graph features."""
    application_id: str
    degree_centrality: float = 0.0
    node_degree: int = 0
    connected_component_size: int = 1
    shared_device_count: int = 0
    shared_mobile_count: int = 0
    shared_bank_account_count: int = 0
    dealer_risk_weight: float = 0.0
    serial_guarantor_count: int = 0
    application_velocity_24h: int = 0
    ego_graph_density: float = 0.0
    network_risk_index: float = 0.0
    is_graph_anomaly: bool = False
    
    # Financial ratio features
    debt_to_income_ratio: float = 0.0
    high_ticket_flag: bool = False
    
    # Explainability factors
    top_risk_factors: List[Dict[str, Any]] = Field(default_factory=list)


def extract_features(
    app_input: ApplicationInput,
    topological_metrics: Dict[str, Any],
) -> GraphFeatures:
    """Combine application financial data with graph topological metrics into a unified feature set."""
    # Financial indicators
    monthly_income = max(1000.0, float(app_input.monthly_income))
    approx_emi = (float(app_input.requested_amount) / max(1, app_input.tenure_months)) * 1.15
    dti = round(approx_emi / monthly_income, 4)
    high_ticket = bool(app_input.requested_amount >= 300000.0)

    # Risk factor explanations
    factors: List[Dict[str, Any]] = []
    
    shared_dev = topological_metrics.get("shared_device_count", 0)
    if shared_dev > 0:
        factors.append({
            "factor": "SHARED_DEVICE",
            "contribution": min(shared_dev * 20, 35),
            "description": f"Device is shared with {shared_dev} other loan applications",
            "observed": shared_dev,
        })

    shared_mob = topological_metrics.get("shared_mobile_count", 0)
    if shared_mob > 0:
        factors.append({
            "factor": "SHARED_MOBILE",
            "contribution": min(shared_mob * 15, 25),
            "description": f"Mobile identifier is recycled across {shared_mob} applications",
            "observed": shared_mob,
        })

    shared_acc = topological_metrics.get("shared_bank_account_count", 0)
    if shared_acc > 0:
        factors.append({
            "factor": "SHARED_BANK_ACCOUNT",
            "contribution": min(shared_acc * 18, 30),
            "description": f"Disbursement bank account linked to {shared_acc} other applications (mule pattern)",
            "observed": shared_acc,
        })

    dealer_weight = topological_metrics.get("dealer_risk_weight", 0.0)
    if dealer_weight >= 1.0:
        factors.append({
            "factor": "HIGH_RISK_DEALER",
            "contribution": 20,
            "description": "Dealer has flagged high-risk or blocked status in syndicate registry",
            "observed": dealer_weight,
        })

    serial_guar = topological_metrics.get("serial_guarantor_count", 0)
    if serial_guar > 0:
        factors.append({
            "factor": "SERIAL_GUARANTOR",
            "contribution": min(serial_guar * 10, 20),
            "description": f"Guarantor is backing {serial_guar} other distinct borrowers",
            "observed": serial_guar,
        })

    velocity = topological_metrics.get("application_velocity_24h", 0)
    if velocity > 0:
        factors.append({
            "factor": "HIGH_VELOCITY",
            "contribution": min(velocity * 10, 20),
            "description": f"Customer submitted {velocity} other applications within 24 hours",
            "observed": velocity,
        })

    comp_size = topological_metrics.get("connected_component_size", 1)
    if comp_size >= 8:
        factors.append({
            "factor": "LARGE_CONNECTED_SYNDICATE",
            "contribution": min(int(comp_size * 1.5), 25),
            "description": f"Application is part of a dense connected component of {comp_size} entities",
            "observed": comp_size,
        })

    return GraphFeatures(
        application_id=app_input.application_id,
        degree_centrality=topological_metrics.get("degree_centrality", 0.0),
        node_degree=topological_metrics.get("node_degree", 0),
        connected_component_size=comp_size,
        shared_device_count=shared_dev,
        shared_mobile_count=shared_mob,
        shared_bank_account_count=shared_acc,
        dealer_risk_weight=dealer_weight,
        serial_guarantor_count=serial_guar,
        application_velocity_24h=velocity,
        ego_graph_density=topological_metrics.get("ego_graph_density", 0.0),
        network_risk_index=topological_metrics.get("network_risk_index", 0.0),
        is_graph_anomaly=topological_metrics.get("is_graph_anomaly", False),
        debt_to_income_ratio=dti,
        high_ticket_flag=high_ticket,
        top_risk_factors=factors,
    )
