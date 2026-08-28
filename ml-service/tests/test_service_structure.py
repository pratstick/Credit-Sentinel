import unittest
from pathlib import Path


class ServiceStructureTests(unittest.TestCase):
    def test_health_route_is_declared(self) -> None:
        source = (Path(__file__).parents[1] / "app" / "main.py").read_text()
        self.assertIn('@app.get("/health")', source)


if __name__ == "__main__":
    unittest.main()
