"""Unit tests for Phase 6: Supervised & Anomaly ML Models."""
import unittest
from app.features import GraphFeatures
from app.models import SentinelMLPipeline, ModelEvaluationMetrics


class ModelInferenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.pipeline = SentinelMLPipeline()

    def test_pipeline_is_trained_and_has_metrics(self) -> None:
        """Pipeline should initialize trained models and calculate non-zero evaluation benchmarks."""
        self.assertTrue(self.pipeline.is_trained)
        self.assertIsNotNone(self.pipeline.metrics)
        self.assertIsInstance(self.pipeline.metrics, ModelEvaluationMetrics)
        # Verify valid metric ranges
        self.assertGreaterEqual(self.pipeline.metrics.roc_auc, 0.70)
        self.assertGreaterEqual(self.pipeline.metrics.f1, 0.60)
        self.assertGreater(self.pipeline.metrics.test_samples, 0)

    def test_clean_borrower_ml_scoring(self) -> None:
        """Clean borrower should receive low fraud probability and low ML risk score."""
        clean_features = GraphFeatures(
            application_id="APP-CLEAN-101",
            degree_centrality=0.02,
            node_degree=5,
            connected_component_size=6,
            shared_device_count=0,
            shared_mobile_count=0,
            shared_bank_account_count=0,
            dealer_risk_weight=0.0,
            serial_guarantor_count=0,
            application_velocity_24h=0,
            ego_graph_density=0.1,
            network_risk_index=0.05,
            debt_to_income_ratio=0.18,
            high_ticket_flag=False,
        )

        result = self.pipeline.score(clean_features)
        self.assertEqual(result.application_id, "APP-CLEAN-101")
        self.assertLess(result.ml_risk_score, 40)
        self.assertLess(result.fraud_probability, 0.40)
        self.assertFalse(result.is_anomaly)

    def test_syndicate_fraud_ring_ml_scoring(self) -> None:
        """High-risk graph features should trigger elevated ML risk score and anomaly flags."""
        syndicate_features = GraphFeatures(
            application_id="APP-DEMO-001",
            degree_centrality=0.12,
            node_degree=15,
            connected_component_size=18,
            shared_device_count=5,
            shared_mobile_count=5,
            shared_bank_account_count=5,
            dealer_risk_weight=1.0,
            serial_guarantor_count=0,
            application_velocity_24h=1,
            ego_graph_density=0.35,
            network_risk_index=0.85,
            debt_to_income_ratio=0.15,  # clean income!
            high_ticket_flag=False,
        )

        result = self.pipeline.score(syndicate_features)
        self.assertEqual(result.application_id, "APP-DEMO-001")
        self.assertGreaterEqual(result.ml_risk_score, 65)
        self.assertGreater(result.fraud_probability, 0.50)
        self.assertGreater(len(result.top_feature_contributions), 0)


if __name__ == "__main__":
    unittest.main()
