import unittest
from pathlib import Path

from data_contracts.validator import validate_contract

DATA = Path(__file__).resolve().parent.parent / "sample_data"


class TestContractValidator(unittest.TestCase):
    def test_valid_feed_passes(self) -> None:
        res = validate_contract(DATA / "orders_contract.json", DATA / "orders_valid.csv")
        self.assertEqual(res["status"], "PASS")
        self.assertFalse(res["breaking_schema_change"])
        self.assertEqual(res["violation_count"], 0)

    def test_breaking_feed_fails_with_details(self) -> None:
        res = validate_contract(DATA / "orders_contract.json", DATA / "orders_breaking.csv")
        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(res["breaking_schema_change"])
        self.assertEqual(res["missing_required_columns"], ["status"])
        rules = {v["rule"] for v in res["violations"]}
        self.assertTrue({"PATTERN", "MIN_BOUND", "UNIQUE", "TYPE_ISO_DATE"}.issubset(rules))


if __name__ == "__main__":
    unittest.main()
