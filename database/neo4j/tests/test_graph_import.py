import json
import sys
import unittest
from pathlib import Path

GRAPH_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GRAPH_DIR))

from generate_graph_import import load_json, render


class GraphImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = GRAPH_DIR.parent.parent
        cls.dataset = load_json(root / "data-generator/output/dataset.json")
        cls.cypher = render(cls.dataset)

    def test_schema_has_all_canonical_constraints(self):
        schema = (GRAPH_DIR / "schema.cypher").read_text(encoding="utf-8")
        for label in ("Customer", "Application", "Device", "Mobile", "BankAccount", "Dealer", "Location"):
            self.assertIn(f"(node:{label})", schema)

    def test_import_contains_canonical_nodes_and_relationships(self):
        for label in ("Customer", "Application", "Device", "Mobile", "BankAccount", "Dealer", "Location"):
            self.assertIn(f"MERGE (node:{label}", self.cypher)
        for relationship in ("SUBMITTED", "USES_DEVICE", "OWNS_MOBILE", "DISBURSED_TO", "FACILITATED_BY", "LOCATED_AT", "GUARANTOR_FOR"):
            self.assertIn(f"[:{relationship}]", self.cypher)

    def test_one_application_has_all_required_graph_edges(self):
        app = next(item for item in self.dataset["applications"] if item["application_id"] == "APP-DEMO-001")
        for entity_id in (app["customer_id"], app["device_id"], app["mobile_id"], app["bank_account_id"], app["dealer_id"], app["location_id"]):
            self.assertIn(entity_id, self.cypher)

    def test_ground_truth_is_not_imported(self):
        self.assertNotIn("FraudRing", self.cypher)
        self.assertNotIn("fraud_rings", self.cypher)
        self.assertNotIn("fraud_ring_members", self.cypher)

    def test_render_is_deterministic(self):
        self.assertEqual(self.cypher, render(json.loads(json.dumps(self.dataset))))


if __name__ == "__main__":
    unittest.main()
