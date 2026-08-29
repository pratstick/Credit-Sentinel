import unittest
import os
from adapters.ieee_cis_adapter import IeeeCisAdapter
from adapters.lending_club_adapter import LendingClubAdapter
from adapters.huggingface_fraud_adapter import HuggingFaceFraudAdapter
from ingest_public import generate_ieee_sample, generate_lc_sample

class PublicDatasetAdapterTests(unittest.TestCase):
    def setUp(self):
        self.ieee_adapter = IeeeCisAdapter()
        self.lc_adapter = LendingClubAdapter()
        self.hf_adapter = HuggingFaceFraudAdapter()

    def test_ieee_cis_transformation(self):
        """Verifies IEEE-CIS transaction translation into canonical entities."""
        raw_records = generate_ieee_sample(50)
        bundle = self.ieee_adapter.transform(raw_records)

        self.assertEqual(len(bundle.applications), 50)
        self.assertGreater(len(bundle.customers), 0)
        self.assertGreater(len(bundle.devices), 0)
        self.assertGreater(len(bundle.bank_accounts), 0)

        # Check application structure
        app = bundle.applications[0]
        self.assertTrue(app["application_id"].startswith("APP-IEEE-"))
        self.assertTrue(app["customer_id"].startswith("CUS-IEEE-"))
        self.assertTrue(app["device_id"].startswith("DEV-IEEE-"))
        self.assertTrue(app["bank_account_id"].startswith("ACC-IEEE-"))
        self.assertGreater(app["requested_amount"], 0)

    def test_ieee_cis_fraud_ring_extraction(self):
        """Verifies that fraud ground truth in IEEE-CIS translates to fraud ring entities."""
        raw_records = generate_ieee_sample(50)
        bundle = self.ieee_adapter.transform(raw_records)

        self.assertGreater(len(bundle.fraud_rings), 0)
        self.assertGreater(len(bundle.fraud_ring_members), 0)

        for ring in bundle.fraud_rings:
            self.assertTrue(ring["ring_id"].startswith("FR-IEEE-"))
            self.assertEqual(ring["pattern_type"], "PATTERN_A_SHARED_DEVICE")

    def test_lending_club_transformation(self):
        """Verifies LendingClub loan records translation into canonical entities."""
        raw_records = generate_lc_sample(50)
        bundle = self.lc_adapter.transform(raw_records)

        self.assertEqual(len(bundle.applications), 50)
        self.assertEqual(len(bundle.customers), 50)

        app = bundle.applications[0]
        self.assertTrue(app["application_id"].startswith("APP-LC-"))
        self.assertTrue(app["customer_id"].startswith("CUS-LC-"))
        self.assertIn(app["loan_type"], ["Two-Wheeler", "Consumer Durable", "Used-Car", "Commercial Vehicle", "Tractor", "Personal"])

    def test_huggingface_fraud_transformation(self):
        """Verifies Hugging Face transaction fraud dataset translation into canonical entities."""
        sample_records = [
            {"step": 1, "type": "TRANSFER", "amount": 105000.0, "nameOrig": "sdv-pii-001", "nameDest": "sdv-pii-mule1", "isFraud": 1},
            {"step": 1, "type": "CASH_OUT", "amount": 95000.0, "nameOrig": "sdv-pii-002", "nameDest": "sdv-pii-mule1", "isFraud": 1},
            {"step": 2, "type": "PAYMENT", "amount": 45000.0, "nameOrig": "sdv-pii-003", "nameDest": "sdv-pii-clean1", "isFraud": 0},
        ]
        bundle = self.hf_adapter.transform(sample_records)

        self.assertEqual(len(bundle.applications), 3)
        self.assertEqual(len(bundle.customers), 3)
        self.assertEqual(len(bundle.fraud_rings), 1)
        self.assertEqual(len(bundle.fraud_ring_members), 2)
        self.assertTrue(bundle.applications[0]["application_id"].startswith("APP-HF-"))
        self.assertEqual(bundle.fraud_rings[0]["pattern_type"], "SHARED_ACCOUNT")

    def test_export_integrity(self):
        """Verifies SQL, Cypher, and JSON exporters generate non-empty files."""
        raw_records = generate_ieee_sample(10)
        bundle = self.ieee_adapter.transform(raw_records)

        os.makedirs("/tmp/test_exports", exist_ok=True)
        sql_file = "/tmp/test_exports/test.sql"
        cypher_file = "/tmp/test_exports/test.cypher"
        json_file = "/tmp/test_exports/test.json"

        self.ieee_adapter.export_sql(bundle, sql_file)
        self.ieee_adapter.export_cypher(bundle, cypher_file)
        self.ieee_adapter.export_json(bundle, json_file)

        self.assertTrue(os.path.exists(sql_file))
        self.assertTrue(os.path.getsize(sql_file) > 100)
        self.assertTrue(os.path.exists(cypher_file))
        self.assertTrue(os.path.getsize(cypher_file) > 100)
        self.assertTrue(os.path.exists(json_file))
        self.assertTrue(os.path.getsize(json_file) > 100)

if __name__ == "__main__":
    unittest.main()
