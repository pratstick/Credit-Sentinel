"""Graph engine for constructing lending entity networks and calculating topological features."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
import networkx as nx


class LendingGraphEngine:
    """In-memory Graph Engine using NetworkX to analyze multi-hop lending relationships."""

    def __init__(self) -> None:
        self.graph: nx.Graph = nx.Graph()
        self._application_nodes: Set[str] = set()
        self._dealer_tiers: Dict[str, str] = {}
        self._application_timestamps: Dict[str, datetime] = {}
        self._customer_applications: Dict[str, List[Tuple[str, datetime]]] = {}

    def clear(self) -> None:
        """Clear graph state."""
        self.graph.clear()
        self._application_nodes.clear()
        self._dealer_tiers.clear()
        self._application_timestamps.clear()
        self._customer_applications.clear()

    def register_dealer(self, dealer_id: str, risk_tier: str = "LOW") -> None:
        """Register a dealer with a known risk tier."""
        self._dealer_tiers[dealer_id] = (risk_tier or "LOW").upper()
        self.graph.add_node(f"Dealer:{dealer_id}", type="Dealer", risk_tier=self._dealer_tiers[dealer_id])

    def add_application_subgraph(
        self,
        application_id: str,
        customer_id: str,
        device_id: Optional[str] = None,
        mobile_id: Optional[str] = None,
        bank_account_id: Optional[str] = None,
        dealer_id: Optional[str] = None,
        location_id: Optional[str] = None,
        guarantor_customer_id: Optional[str] = None,
        created_at: Optional[Any] = None,
        dealer_risk_tier: Optional[str] = None,
    ) -> None:
        """Add an application and its canonical entity relationships to the graph."""
        app_node = f"Application:{application_id}"
        self.graph.add_node(app_node, type="Application", id=application_id)
        self._application_nodes.add(app_node)

        # Parse timestamp
        dt: datetime
        if isinstance(created_at, str):
            try:
                dt = datetime.fromisoformat(created_at)
            except Exception:
                dt = datetime.now()
        elif isinstance(created_at, datetime):
            dt = created_at
        else:
            dt = datetime.now()

        self._application_timestamps[application_id] = dt

        # Customer -> Application
        cust_node = f"Customer:{customer_id}"
        self.graph.add_node(cust_node, type="Customer", id=customer_id)
        self.graph.add_edge(cust_node, app_node, relation="SUBMITTED")

        if customer_id not in self._customer_applications:
            self._customer_applications[customer_id] = []
        self._customer_applications[customer_id].append((application_id, dt))

        # Application -> Device
        if device_id:
            dev_node = f"Device:{device_id}"
            self.graph.add_node(dev_node, type="Device", id=device_id)
            self.graph.add_edge(app_node, dev_node, relation="USES_DEVICE")

        # Application -> Mobile
        if mobile_id:
            mob_node = f"Mobile:{mobile_id}"
            self.graph.add_node(mob_node, type="Mobile", id=mobile_id)
            self.graph.add_edge(app_node, mob_node, relation="OWNS_MOBILE")

        # Application -> BankAccount
        if bank_account_id:
            acc_node = f"BankAccount:{bank_account_id}"
            self.graph.add_node(acc_node, type="BankAccount", id=bank_account_id)
            self.graph.add_edge(app_node, acc_node, relation="DISBURSED_TO")

        # Application -> Dealer
        if dealer_id:
            if dealer_risk_tier:
                self.register_dealer(dealer_id, dealer_risk_tier)
            dlr_node = f"Dealer:{dealer_id}"
            if not self.graph.has_node(dlr_node):
                self.graph.add_node(dlr_node, type="Dealer", id=dealer_id, risk_tier=self._dealer_tiers.get(dealer_id, "LOW"))
            self.graph.add_edge(app_node, dlr_node, relation="FACILITATED_BY")

        # Application -> Location
        if location_id:
            loc_node = f"Location:{location_id}"
            self.graph.add_node(loc_node, type="Location", id=location_id)
            self.graph.add_edge(app_node, loc_node, relation="LOCATED_AT")

        # Guarantor -> Customer
        if guarantor_customer_id:
            guar_node = f"Customer:{guarantor_customer_id}"
            self.graph.add_node(guar_node, type="Customer", id=guarantor_customer_id)
            self.graph.add_edge(guar_node, cust_node, relation="GUARANTOR_FOR")

    def load_dataset(self, dataset: Dict[str, Any]) -> None:
        """Load a full synthetic dataset into the graph engine."""
        self.clear()

        for dealer in dataset.get("dealers", []):
            self.register_dealer(dealer["dealer_id"], dealer.get("risk_tier", "LOW"))

        for app in dataset.get("applications", []):
            self.add_application_subgraph(
                application_id=app["application_id"],
                customer_id=app["customer_id"],
                device_id=app.get("device_id"),
                mobile_id=app.get("mobile_id"),
                bank_account_id=app.get("bank_account_id"),
                dealer_id=app.get("dealer_id"),
                location_id=app.get("location_id"),
                guarantor_customer_id=app.get("guarantor_customer_id"),
                created_at=app.get("created_at"),
            )

    def extract_topological_metrics(self, application_id: str) -> Dict[str, Any]:
        """Compute topological and graph-derived features for an application."""
        app_node = f"Application:{application_id}"

        if not self.graph.has_node(app_node):
            return {
                "application_id": application_id,
                "degree_centrality": 0.0,
                "node_degree": 0,
                "connected_component_size": 1,
                "shared_device_count": 0,
                "shared_mobile_count": 0,
                "shared_bank_account_count": 0,
                "dealer_risk_weight": 0.0,
                "serial_guarantor_count": 0,
                "application_velocity_24h": 0,
                "ego_graph_density": 0.0,
                "network_risk_index": 0.0,
                "is_graph_anomaly": False,
            }

        # 1. Direct Degree
        node_degree = self.graph.degree(app_node)
        total_nodes = max(1, self.graph.number_of_nodes())
        degree_centrality = round(node_degree / total_nodes, 4)

        # 2. Connected Component Size
        comp_nodes = nx.node_connected_component(self.graph, app_node)
        comp_size = len(comp_nodes)

        # 3. 2-Hop Shared Entities (Device, Mobile, BankAccount, Dealer)
        shared_device_count = 0
        shared_mobile_count = 0
        shared_bank_account_count = 0
        dealer_risk_weight = 0.0
        serial_guarantor_count = 0

        neighbors = list(self.graph.neighbors(app_node))

        for n in neighbors:
            ntype = self.graph.nodes[n].get("type")
            peer_apps = [p for p in self.graph.neighbors(n) if p.startswith("Application:") and p != app_node]

            if ntype == "Device":
                shared_device_count += len(peer_apps)
            elif ntype == "Mobile":
                shared_mobile_count += len(peer_apps)
            elif ntype == "BankAccount":
                shared_bank_account_count += len(peer_apps)
            elif ntype == "Dealer":
                tier = self.graph.nodes[n].get("risk_tier", "LOW")
                if tier in ("HIGH", "BLOCKED"):
                    dealer_risk_weight = 1.0
                elif tier == "MEDIUM":
                    dealer_risk_weight = 0.5
            elif ntype == "Customer":
                for g in self.graph.neighbors(n):
                    if g.startswith("Customer:") and g != n:
                        other_custs = [c for c in self.graph.neighbors(g) if c.startswith("Customer:") and c != n]
                        serial_guarantor_count += len(other_custs)

        # 4. Ego network density (2-hop subgraph)
        ego_nodes = set(neighbors) | {app_node}
        for n in neighbors:
            ego_nodes.update(self.graph.neighbors(n))
        ego_subgraph = self.graph.subgraph(ego_nodes)
        ego_density = round(nx.density(ego_subgraph), 4) if len(ego_nodes) > 1 else 0.0

        # 5. Application Velocity in 24h window
        velocity_24h = 0
        app_dt = self._application_timestamps.get(application_id)
        if app_dt:
            cust_node = next((n for n in neighbors if n.startswith("Customer:")), None)
            if cust_node:
                cust_id = cust_node.split(":", 1)[1]
                cust_apps = self._customer_applications.get(cust_id, [])
                for other_id, other_dt in cust_apps:
                    if other_id != application_id:
                        diff_hours = abs((app_dt - other_dt).total_seconds()) / 3600.0
                        if diff_hours <= 24.0:
                            velocity_24h += 1

        # 6. Network Risk Index (Composite topological anomaly indicator)
        risk_score = 0.0
        risk_score += min(shared_device_count * 0.25, 0.40)
        risk_score += min(shared_mobile_count * 0.20, 0.30)
        risk_score += min(shared_bank_account_count * 0.20, 0.30)
        risk_score += dealer_risk_weight * 0.20
        risk_score += min(serial_guarantor_count * 0.15, 0.20)
        risk_score += min(velocity_24h * 0.10, 0.20)
        risk_score += min((comp_size / 20.0) * 0.20, 0.20)

        network_risk_index = round(min(risk_score, 1.0), 4)
        is_graph_anomaly = bool(network_risk_index >= 0.40 or comp_size >= 8 or shared_device_count >= 2)

        return {
            "application_id": application_id,
            "degree_centrality": degree_centrality,
            "node_degree": node_degree,
            "connected_component_size": comp_size,
            "shared_device_count": shared_device_count,
            "shared_mobile_count": shared_mobile_count,
            "shared_bank_account_count": shared_bank_account_count,
            "dealer_risk_weight": dealer_risk_weight,
            "serial_guarantor_count": serial_guarantor_count,
            "application_velocity_24h": velocity_24h,
            "ego_graph_density": ego_density,
            "network_risk_index": network_risk_index,
            "is_graph_anomaly": is_graph_anomaly,
        }
