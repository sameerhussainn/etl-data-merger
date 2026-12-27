import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from etl_merger import merge_files  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data"
MAPPING = {"customers_b.csv": {"full_name": "name", "email_address": "email", "town": "city"}}


class TestMerge(unittest.TestCase):
    def setUp(self):
        self.rows, self.cols, self.stats = merge_files(
            [str(DATA / "customers_a.csv"), str(DATA / "customers_b.csv")],
            MAPPING, ["email"], ["name", "email"],
        )

    def test_schema_mapping_applied(self):
        self.assertEqual(self.cols[:2], ["email", "name"])
        self.assertIn("city", self.cols)

    def test_dedupe_case_insensitive(self):
        emails = [r["email"].lower() for r in self.rows]
        self.assertEqual(len(emails), len(set(emails)))
        self.assertEqual(self.stats["rows_deduplicated"], 2)

    def test_validation_rejects_missing_required(self):
        self.assertEqual(self.stats["rows_rejected_missing_required"], 1)

    def test_counts(self):
        self.assertEqual(self.stats["rows_read"], 6)
        self.assertEqual(self.stats["rows_written"], 3)


if __name__ == "__main__":
    unittest.main()
