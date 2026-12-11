import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from parsers import parse_billing_file, parse_log_file
from report import build_report, save_csv_report, save_json_report


class AnalyzerTests(unittest.TestCase):
    def test_sample_log_counts_and_malformed_lines(self):
        result = parse_log_file(ROOT / "app.log")

        self.assertEqual(
            result["services"],
            {
                "web": {"ERROR": 2, "WARNING": 5},
                "db": {"ERROR": 2, "WARNING": 3},
                "auth": {"ERROR": 1, "WARNING": 2},
                "payments": {"ERROR": 1, "WARNING": 1},
            },
        )
        self.assertEqual(result["malformed_lines"], 2)
        self.assertEqual(result["busiest_minute"], "2026-12-11 09:00")
        self.assertEqual(result["busiest_minute_count"], 5)

    def test_sample_billing_totals(self):
        result = parse_billing_file(ROOT / "billing.csv")

        self.assertEqual(result["platform"]["cost"], 1646.15)
        self.assertEqual(result["platform"]["budget"], 2050.00)
        self.assertEqual(result["data"]["cost"], 1700.80)
        self.assertEqual(result["data"]["budget"], 1500.00)
        self.assertEqual(result["analytics"]["cost"], 665.10)
        self.assertEqual(result["analytics"]["budget"], 1000.00)
        self.assertEqual(result["payments"]["cost"], 1961.05)
        self.assertEqual(result["payments"]["budget"], 1950.00)

    def test_reports_are_written_and_valid(self):
        log_data = parse_log_file(ROOT / "app.log")
        billing_data = parse_billing_file(ROOT / "billing.csv")
        report = build_report(log_data, billing_data)

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path = Path(temp_dir) / "report.json"
            csv_path = Path(temp_dir) / "report.csv"
            save_json_report(report, json_path)
            save_csv_report(report, csv_path)

            with json_path.open(encoding="utf-8") as file:
                saved_json = json.load(file)
            self.assertEqual(saved_json, report)

            with csv_path.open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            payments = next(row for row in rows if row["service"] == "payments")
            self.assertEqual(payments["over_budget"], "True")
            self.assertEqual(payments["total_cost"], "1961.05")

    def test_missing_input_exits_with_status_one(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py"), "missing.log", str(ROOT / "billing.csv")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("was not found", result.stdout)


if __name__ == "__main__":
    unittest.main()
