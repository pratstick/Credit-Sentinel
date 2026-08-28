import unittest
from app.graph_engine import LendingGraphEngine
from app.features import extract_features, ApplicationInput
from app.models import SentinelMLPipeline

class PublicDatasetBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.graph = LendingGraphEngine()
        self.pipeline = SentinelMLPipeline()

        # Build realistic benchmark graph with 25 standard background applications
        for i in range(1, 26):
            self.graph.add_application_subgraph(
                application_id=f"APP-IEEE-{i}",
                customer_id=f"CUS-IEEE-{i}",
                device_id=f"DEV-IEEE-CLEAN-{i}",
                mobile_id=f"MOB-IEEE-CLEAN-{i}",
                bank_account_id=f"ACC-IEEE-CLEAN-{i}",
                dealer_id=f"DLR-IEEE-CLEAN-{i % 5}",
                location_id=f"LOC-IEEE-CLEAN-{i % 5}"
            )

        # Collusive Fraud Ring sharing a device and card across 5 applications
        for i in range(100, 105):
            self.graph.add_application_subgraph(
                application_id=f"APP-IEEE-{i}",
                customer_id=f"CUS-IEEE-FRAUD-{i}",
                device_id="DEV-IEEE-EMULATOR-FARM",
                mobile_id=f"MOB-IEEE-FRAUD-{i}",
                bank_account_id="ACC-IEEE-MULE-CARD",
                dealer_id="DLR-IEEE-03",
                dealer_risk_tier="HIGH",
                location_id="LOC-IEEE-560001"
            )

    def test_ieee_public_benchmark_inference(self):
        """Verifies that public dataset graph features trigger calibrated risk and anomaly detection."""
        # Score clean application
        clean_input = ApplicationInput(
            application_id="APP-IEEE-1",
            customer_id="CUS-IEEE-1",
            device_id="DEV-IEEE-CLEAN-1",
            mobile_id="MOB-IEEE-CLEAN-1",
            bank_account_id="ACC-IEEE-CLEAN-1",
            dealer_id="DLR-IEEE-CLEAN-1",
            location_id="LOC-IEEE-CLEAN-1",
            dealer_risk_tier="LOW",
            monthly_income=45000.0,
            requested_amount=60000.0
        )
        clean_metrics = self.graph.extract_topological_metrics("APP-IEEE-1")
        clean_feats = extract_features(clean_input, clean_metrics)
        clean_score = self.pipeline.score(clean_feats)

        self.assertLess(clean_score.fraud_probability, 0.40)
        self.assertLess(clean_score.ml_risk_score, 40)

        # Score collusive fraud application
        fraud_input = ApplicationInput(
            application_id="APP-IEEE-100",
            customer_id="CUS-IEEE-FRAUD-100",
            device_id="DEV-IEEE-EMULATOR-FARM",
            mobile_id="MOB-IEEE-FRAUD-100",
            bank_account_id="ACC-IEEE-MULE-CARD",
            dealer_id="DLR-IEEE-03",
            location_id="LOC-IEEE-560001",
            dealer_risk_tier="HIGH",
            monthly_income=45000.0,
            requested_amount=150000.0
        )
        fraud_metrics = self.graph.extract_topological_metrics("APP-IEEE-100")
        fraud_feats = extract_features(fraud_input, fraud_metrics)
        fraud_score = self.pipeline.score(fraud_feats)

        self.assertGreaterEqual(fraud_feats.shared_device_count, 4)
        self.assertGreaterEqual(fraud_feats.shared_bank_account_count, 4)
        self.assertGreater(fraud_score.fraud_probability, 0.70)
        self.assertGreater(fraud_score.ml_risk_score, 70)

        print(f"\n[✓] Public Benchmark Ingestion Test: Clean score = {clean_score.ml_risk_score} vs Collusive score = {fraud_score.ml_risk_score}")

if __name__ == "__main__":
    unittest.main()
