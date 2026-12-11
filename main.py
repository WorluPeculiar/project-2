"""Command-line entry point for the Log & Cost Analyzer."""

import os
import sys

from parsers import parse_billing_file, parse_log_file
from report import (
    build_report,
    display_report,
    save_csv_report,
    save_json_report,
)


def main():
    if len(sys.argv) != 3:
        print("Usage: python main.py app.log billing.csv")
        return 1

    log_filename, billing_filename = sys.argv[1], sys.argv[2]

    for filename in (log_filename, billing_filename):
        if not os.path.isfile(filename):
            print(f"Error: input file '{filename}' was not found.")
            return 1

    try:
        log_data = parse_log_file(log_filename)
        billing_data = parse_billing_file(billing_filename)
        report = build_report(log_data, billing_data)

        display_report(report)
        save_json_report(report)
        save_csv_report(report)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}")
        return 1

    print("\nReports saved to report.json and report.csv.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
