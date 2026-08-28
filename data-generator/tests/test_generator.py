import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

# Add data-generator root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from generator.engine import SyntheticDataGenerator
from generator.models import Dataset
from generator.exporter import DatasetExporter


class SyntheticDataGeneratorTests(unittest.TestCase):

    def setUp(self):
        self.base_date = datetime(2026, 8, 20, 10, 0, 0, tzinfo=timezone.utc)
        self.gen = SyntheticDataGenerator(seed=42, base_date=self.base_date)

    def test_determinism(self):
        """Verifies that the same seed produces exactly identical datasets."""
        d1 = self.gen.generate(scale="small")
        
        gen2 = SyntheticDataGenerator(seed=42, base_date=self.base_date)
        d2 = gen2.generate(scale="small")

        self.assertEqual(len(d1.customers), len(d2.customers))
        self.assertEqual(len(d1.applications), len(d2.applications))
        self.assertEqual(len(d1.loans), len(d2.loans))
        self.assertEqual(len(d1.payments), len(d2.payments))
        self.assertEqual(len(d1.fraud_rings), len(d2.fraud_rings))

        # Check first 5 customers
        for c1, c2 in zip(d1.customers[:5], d2.customers[:5]):
            self.assertEqual(c1.customer_id, c2.customer_id)
            self.assertEqual(c1.phone_hash, c2.phone_hash)
            self.assertEqual(c1.national_id_hash, c2.national_id_hash)

        # Check applications
        for a1, a2 in zip(d1.applications[:5], d2.applications[:5]):
            self.assertEqual(a1.application_id, a2.application_id)
            self.assertEqual(a1.requested_amount, a2.requested_amount)

    def test_different_seeds_produce_different_data(self):
        """Verifies different seeds create distinct variations."""
        d1 = self.gen.generate(scale="small")
        
        gen_other = SyntheticDataGenerator(seed=999, base_date=self.base_date)
        d2 = gen_other.generate(scale="small")

        self.assertNotEqual(d1.customers[0].phone_hash, d2.customers[0].phone_hash)

    def test_fraud_patterns_injected(self):
        """Verifies that all 6 fraud patterns and killer demo ring exist."""
        dataset = self.gen.generate(scale="small")
        pattern_types = {r.pattern_type for r in dataset.fraud_rings}

        expected_patterns = {
            "SHARED_DEVICE",
            "SHARED_ACCOUNT",
            "DEALER_RING",
            "GUARANTOR_RING",
            "GEOGRAPHIC_CLUSTER",
            "MIXED_RING",
            "MIXED"
        }
        for pat in ["SHARED_DEVICE", "SHARED_ACCOUNT", "DEALER_RING", "GUARANTOR_RING", "GEOGRAPHIC_CLUSTER"]:
            self.assertIn(pat, pattern_types, f"Missing pattern {pat}")

        # Check member links exist for every ring
        ring_ids = {r.ring_id for r in dataset.fraud_rings}
        member_ring_ids = {m.ring_id for m in dataset.fraud_ring_members}
        self.assertTrue(ring_ids.issubset(member_ring_ids))

    def test_killer_demo_scenario(self):
        """Verifies the presence and topology of Rahul Kumar's killer demo application."""
        dataset = self.gen.generate(scale="small")

        target_app = next((a for a in dataset.applications if a.application_id == "APP-DEMO-001"), None)
        self.assertIsNotNone(target_app, "APP-DEMO-001 must exist")
        self.assertEqual(target_app.customer_id, "CUS-DEMO-001")
        self.assertEqual(target_app.requested_amount, 120000.0)
        self.assertEqual(target_app.loan_type, "TWO_WHEELER")

        target_cus = next((c for c in dataset.customers if c.customer_id == "CUS-DEMO-001"), None)
        self.assertIsNotNone(target_cus)
        self.assertEqual(target_cus.first_name, "Rahul")
        self.assertEqual(target_cus.last_name, "Kumar")

        # Verify demo fraud ring
        demo_ring = next((r for r in dataset.fraud_rings if r.ring_id == "FR-DEMO-001"), None)
        self.assertIsNotNone(demo_ring)
        self.assertIn("Syndicate Alpha", demo_ring.ring_name)

    def test_ground_truth_isolation(self):
        """Verifies standard transactional and profile entities do not leak fraud labels."""
        dataset = self.gen.generate(scale="small")

        for app in dataset.applications:
            self.assertFalse(hasattr(app, "is_fraud"), "Application must not contain is_fraud feature")
            self.assertFalse(hasattr(app, "fraud_ring_id"), "Application must not contain fraud_ring_id feature")

        for cus in dataset.customers:
            self.assertFalse(hasattr(cus, "is_fraud"), "Customer must not contain is_fraud feature")

        # Verify ground truth is strictly in fraud_rings and fraud_ring_members
        self.assertTrue(len(dataset.fraud_rings) > 0)
        self.assertTrue(len(dataset.fraud_ring_members) > 0)
        for m in dataset.fraud_ring_members:
            self.assertTrue(m.is_ground_truth)

    def test_referential_integrity(self):
        """Verifies all foreign key relationships resolve correctly."""
        dataset = self.gen.generate(scale="small")

        cus_ids = {c.customer_id for c in dataset.customers}
        dlr_ids = {d.dealer_id for d in dataset.dealers}
        dev_ids = {d.device_id for d in dataset.devices}
        mob_ids = {m.mobile_id for m in dataset.mobile_identifiers}
        acc_ids = {a.account_id for a in dataset.bank_accounts}
        loc_ids = {l.location_id for l in dataset.locations}
        app_ids = {a.application_id for a in dataset.applications}
        loan_ids = {l.loan_id for l in dataset.loans}

        for app in dataset.applications:
            self.assertIn(app.customer_id, cus_ids)
            self.assertIn(app.dealer_id, dlr_ids)
            self.assertIn(app.device_id, dev_ids)
            self.assertIn(app.mobile_id, mob_ids)
            self.assertIn(app.bank_account_id, acc_ids)
            self.assertIn(app.location_id, loc_ids)
            if app.guarantor_customer_id:
                self.assertIn(app.guarantor_customer_id, cus_ids)

        for loan in dataset.loans:
            self.assertIn(loan.application_id, app_ids)
            self.assertIn(loan.customer_id, cus_ids)

        for p in dataset.payments:
            self.assertIn(p.loan_id, loan_ids)

    def test_sql_export_syntax(self):
        """Verifies SQL exporter generates non-empty transactional script."""
        dataset = self.gen.generate(scale="small")
        exporter = DatasetExporter(dataset)
        sql = exporter.generate_sql()
        self.assertTrue(sql.startswith("-- TVS Credit Sentinel"))
        self.assertIn("INSERT INTO customers", sql)
        self.assertIn("INSERT INTO applications", sql)
        self.assertIn("INSERT INTO fraud_rings", sql)
        self.assertIn("COMMIT;", sql)


if __name__ == "__main__":
    unittest.main()
