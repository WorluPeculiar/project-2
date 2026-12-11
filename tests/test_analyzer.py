"""Automated tests for the Log & Cost Analyzer."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from parsers import parse_billing_file, parse_log_file
from report import build_report, save_csv_report, save_json_report


class AnalyzerTests(unittest.TestCase):
    def test_sample_log_counts_and_malformed_lines(self):
        result = parse_log_file(ROOT / "app.log")
        self.assertEqual(result["services"], {
            "web": {"ERROR": 2, "WARNING": 5},
            "db": {"ERROR": 2, "WARNING": 3},
            "auth": {"ERROR": 1, "WARNING": 2},
            "payments": {"ERROR": 1, "WARNING": 1},
        })
        self.assertEqual(result["malformed_lines"], 2)
        self.assertEqual(result["busiest_minute"], "2026-12-11 09:00")
        self.assertEqual(result["busiest_minute_count"], 5)

    def test_info_and_debug_records_count_toward_busiest_minute(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "events.log"
            path.write_text(
                "2026-01-01 10:00:01 INFO api Started\n"
                "2026-01-01 10:00:02 DEBUG api Checked cache\n"
                "2026-01-01 10:01:01 ERROR api Failed\n",
                encoding="utf-8",
            )
            result = parse_log_file(path)
        self.assertEqual(result["busiest_minute"], "2026-01-01 10:00")
        self.assertEqual(result["busiest_minute_count"], 2)
        self.assertEqual(result["services"]["api"], {"ERROR": 1, "WARNING": 0})

    def test_malformed_log_records_are_skipped(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bad.log"
            path.write_text(
                "\nnot a log line\n"
                "2026-99-99 10:00:00 ERROR api Invalid date\n"
                "2026-01-01 10:00:00 TRACE api Unknown level\n"
                "2026-01-01 10:00:00 ERROR api Valid message\n",
                encoding="utf-8",
            )
            result = parse_log_file(path)
        self.assertEqual(result["malformed_lines"], 4)
        self.assertEqual(result["services"]["api"]["ERROR"], 1)

    def test_empty_log_has_no_busiest_minute(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "empty.log"
            path.write_text("", encoding="utf-8")
            result = parse_log_file(path)
        self.assertIsNone(result["busiest_minute"])
        self.assertEqual(result["busiest_minute_count"], 0)

    def test_sample_billing_totals(self):
        result = parse_billing_file(ROOT / "billing.csv")
        self.assertEqual(result["platform"]["cost"], Decimal("1646.15"))
        self.assertEqual(result["platform"]["budget"], Decimal("2050.00"))
        self.assertEqual(result["data"]["cost"], Decimal("1700.80"))
        self.assertEqual(result["analytics"]["cost"], Decimal("665.10"))
        self.assertEqual(result["payments"]["cost"], Decimal("1961.05"))

    def test_duplicate_billing_rows_are_added_once_against_same_budget(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "billing.csv"
            path.write_text(
                "service,cost,budget\napi,0.10,1.00\napi,0.20,1.00\n",
                encoding="utf-8",
            )
            result = parse_billing_file(path)
        self.assertEqual(result["api"]["cost"], Decimal("0.30"))
        self.assertEqual(result["api"]["budget"], Decimal("1.00"))

    def test_inconsistent_budgets_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "billing.csv"
            path.write_text(
                "service,cost,budget\napi,1.00,5.00\napi,1.00,6.00\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Inconsistent budget"):
                parse_billing_file(path)

    def test_negative_and_non_finite_costs_are_rejected(self):
        for invalid_cost in ("-1.00", "NaN", "Infinity"):
            with self.subTest(cost=invalid_cost):
                with tempfile.TemporaryDirectory() as temp_dir:
                    path = Path(temp_dir) / "billing.csv"
                    path.write_text(
                        f"service,cost,budget\napi,{invalid_cost},5.00\n",
                        encoding="utf-8",
                    )
                    with self.assertRaises(ValueError):
                        parse_billing_file(path)

    def test_report_compares_unrounded_money_values(self):
        log_data = {
            "services": {}, "malformed_lines": 0,
            "busiest_minute": None, "busiest_minute_count": 0,
        }
        billing_data = {
            "api": {"cost": Decimal("1.001"), "budget": Decimal("1.00")}
        }
        result = build_report(log_data, billing_data)
        self.assertTrue(result["services"]["api"]["over_budget"])
        self.assertEqual(result["services"]["api"]["total_cost"], 1.0)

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
                self.assertEqual(json.load(file), report)
            with csv_path.open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            payments = next(row for row in rows if row["service"] == "payments")
            self.assertEqual(payments["over_budget"], "True")
            self.assertEqual(payments["total_cost"], "1961.05")

    def test_missing_input_exits_with_status_one(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py"),
             "missing.log", str(ROOT / "billing.csv")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("was not found", result.stdout)

    def test_wrong_number_of_arguments_exits_with_status_one(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Usage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
