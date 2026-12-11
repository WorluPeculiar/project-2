"""Build, display, and save Log & Cost Analyzer reports."""

import csv
import json

from tabulate import tabulate


def build_report(log_data, billing_data):
    """Combine log counts and billing totals into one report structure."""
    service_names = sorted(set(log_data["services"]) | set(billing_data))
    services = {}

    for service in service_names:
        log_counts = log_data["services"].get(
            service, {"ERROR": 0, "WARNING": 0}
        )
        billing = billing_data.get(service, {"cost": 0.0, "budget": 0.0})
        cost = round(billing["cost"], 2)
        budget = round(billing["budget"], 2)

        services[service] = {
            "errors": log_counts["ERROR"],
            "warnings": log_counts["WARNING"],
            "total_cost": cost,
            "budget": budget,
            "over_budget": cost > budget,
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
    """Print the log and billing summaries as terminal tables."""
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
    print(tabulate(log_rows, headers=["Service", "ERROR", "WARNING"], tablefmt="github"))
    print("\nBILLING SUMMARY")
    print(
        tabulate(
            billing_rows,
            headers=["Service", "Total Cost", "Budget", "Over Budget"],
            tablefmt="github",
        )
    )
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
        "service",
        "errors",
        "warnings",
        "total_cost",
        "budget",
        "over_budget",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for service, details in report["services"].items():
            writer.writerow({"service": service, **details})
