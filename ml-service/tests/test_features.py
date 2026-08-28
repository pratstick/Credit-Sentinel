"""Unit tests for Phase 5: Graph Feature Engineering & Topological Metrics."""
import unittest
from app.graph_engine import LendingGraphEngine
from app.features import ApplicationInput, extract_features


class GraphFeatureEngineeringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = LendingGraphEngine()

    def test_isolated_clean_borrower_metrics(self) -> None:
        """Isolated borrower with unique device, mobile, account should have zero shared counts."""
        self.engine.add_application_subgraph(
            application_id="APP-CLEAN-001",
            customer_id="CUST-CLEAN-001",
            device_id="DEV-CLEAN-001",
            mobile_id="MOB-CLEAN-001",
            bank_account_id="ACC-CLEAN-001",
            dealer_id="DLR-CLEAN-001",
            dealer_risk_tier="LOW",
        )

        metrics = self.engine.extract_topological_metrics("APP-CLEAN-001")
        self.assertEqual(metrics["shared_device_count"], 0)
        self.assertEqual(metrics["shared_mobile_count"], 0)
        self.assertEqual(metrics["shared_bank_account_count"], 0)
        self.assertEqual(metrics["dealer_risk_weight"], 0.0)
        self.assertFalse(metrics["is_graph_anomaly"])
        self.assertLess(metrics["network_risk_index"], 0.3)

    def test_shared_device_cluster_detection(self) -> None:
        """Multiple applications using the same device should register shared device count."""
        # Add 4 applications on the same device
        for i in range(1, 5):
            self.engine.add_application_subgraph(
                application_id=f"APP-DEV-00{i}",
                customer_id=f"CUST-00{i}",
                device_id="DEV-SHARED-100",
                mobile_id=f"MOB-00{i}",
                bank_account_id=f"ACC-00{i}",
            )

        metrics = self.engine.extract_topological_metrics("APP-DEV-001")
        # Should see 3 other applications on the same device
        self.assertEqual(metrics["shared_device_count"], 3)
        self.assertTrue(metrics["is_graph_anomaly"])
        self.assertGreaterEqual(metrics["connected_component_size"], 4)

    def test_killer_demo_rahul_kumar_topology(self) -> None:
        """Rahul Kumar scenario: clean individual DTI, but high graph risk."""
        # Accompanied by 5 syndicate peers on DEV-RING-DEMO-01, MOB-RING-DEMO-01, and DLR-RING-DEMO-01
        self.engine.register_dealer("DLR-RING-DEMO-01", "HIGH")

        for i in range(1, 6):
            self.engine.add_application_subgraph(
                application_id=f"APP-SYNDICATE-{i}",
                customer_id=f"CUST-PEER-{i}",
                device_id="DEV-RING-DEMO-01",
                mobile_id="MOB-RING-DEMO-01",
                bank_account_id="ACC-MULE-001",
                dealer_id="DLR-RING-DEMO-01",
            )

        # Rahul Kumar application
        self.engine.add_application_subgraph(
            application_id="APP-DEMO-001",
            customer_id="CUST-DEMO-001",
            device_id="DEV-RING-DEMO-01",
            mobile_id="MOB-RING-DEMO-01",
            bank_account_id="ACC-MULE-001",
            dealer_id="DLR-RING-DEMO-01",
        )

        metrics = self.engine.extract_topological_metrics("APP-DEMO-001")
        self.assertEqual(metrics["shared_device_count"], 5)
        self.assertEqual(metrics["shared_mobile_count"], 5)
        self.assertEqual(metrics["shared_bank_account_count"], 5)
        self.assertEqual(metrics["dealer_risk_weight"], 1.0)
        self.assertTrue(metrics["is_graph_anomaly"])

        app_input = ApplicationInput(
            application_id="APP-DEMO-001",
            customer_id="CUST-DEMO-001",
            requested_amount=120000.0,
            tenure_months=24,
            monthly_income=45000.0,
            employment_type="SALARIED",
            device_id="DEV-RING-DEMO-01",
            mobile_id="MOB-RING-DEMO-01",
            bank_account_id="ACC-MULE-001",
            dealer_id="DLR-RING-DEMO-01",
        )

        features = extract_features(app_input, metrics)
        self.assertLess(features.debt_to_income_ratio, 0.20)  # Clean individual DTI
        self.assertGreaterEqual(len(features.top_risk_factors), 4)
        factor_names = [f["factor"] for f in features.top_risk_factors]
        self.assertIn("SHARED_DEVICE", factor_names)
        self.assertIn("SHARED_MOBILE", factor_names)
        self.assertIn("SHARED_BANK_ACCOUNT", factor_names)
        self.assertIn("HIGH_RISK_DEALER", factor_names)


if __name__ == "__main__":
    unittest.main()
