"""Build, display, and save Log & Cost Analyzer reports."""

import csv
import json
from decimal import Decimal, ROUND_HALF_UP

from tabulate import tabulate


def _money_as_float(value):
    """Format a monetary value to two decimal places for report output."""
    amount = Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return float(amount)


def build_report(log_data, billing_data):
    """Combine log counts and billing totals into a JSON-friendly report."""
    service_names = sorted(set(log_data["services"]) | set(billing_data))
    services = {}

    for service in service_names:
        log_counts = log_data["services"].get(
            service, {"ERROR": 0, "WARNING": 0}
        )
        billing = billing_data.get(
            service, {"cost": Decimal("0"), "budget": Decimal("0")}
        )
        raw_cost = Decimal(str(billing["cost"]))
        raw_budget = Decimal(str(billing["budget"]))

        services[service] = {
            "errors": log_counts["ERROR"],
            "warnings": log_counts["WARNING"],
            "total_cost": _money_as_float(raw_cost),
            "budget": _money_as_float(raw_budget),
            # Compare unrounded values so a small overrun is not hidden.
            "over_budget": raw_cost > raw_budget,
        }

    return {
        "log_summary": {
            "malformed_lines_skipped": log_data["malformed_lines"],
            "busiest_minute": log_data["busiest_minute"],
            "busiest_minute_event_count": log_data["busiest_minute_count"],
        },
        "services": services,
    }


def display_report(report):
    """Print the log and billing summaries as readable terminal tables."""
    log_rows = [
        [name, details["errors"], details["warnings"]]
        for name, details in report["services"].items()
        if details["errors"] or details["warnings"]
    ]
    billing_rows = [
        [
            name,
            f'{details["total_cost"]:.2f}',
            f'{details["budget"]:.2f}',
            "Yes" if details["over_budget"] else "No",
        ]
        for name, details in report["services"].items()
        if details["total_cost"] or details["budget"]
    ]

    print("\nLOG SUMMARY")
    print(tabulate(
        log_rows,
        headers=["Service", "ERROR", "WARNING"],
        tablefmt="github",
    ))
    print("\nBILLING SUMMARY")
    print(tabulate(
        billing_rows,
        headers=["Service", "Total Cost", "Budget", "Over Budget"],
        tablefmt="github",
    ))
    print(
        "\nMalformed log lines skipped: "
        f'{report["log_summary"]["malformed_lines_skipped"]}'
    )
    busiest = report["log_summary"]["busiest_minute"]
    if busiest:
        print(
            f'Busiest minute: {busiest} '
            f'({report["log_summary"]["busiest_minute_event_count"]} events)'
        )


def save_json_report(report, filename="report.json"):
    """Save the complete report as formatted JSON."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)
        file.write("\n")


def save_csv_report(report, filename="report.csv"):
    """Save one combined row per service to CSV."""
    fieldnames = [
        "service", "errors", "warnings", "total_cost", "budget", "over_budget"
    ]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for service, details in report["services"].items():
            writer.writerow({"service": service, **details})
