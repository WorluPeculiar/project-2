"""Input parsing helpers for the Log & Cost Analyzer."""

import csv
from collections import Counter
from datetime import datetime


def parse_log_file(filename):
    """Count ERROR/WARNING events per service and find the busiest minute.

    Malformed log lines are skipped and included in malformed_lines.
    Expected format: YYYY-MM-DD HH:MM:SS LEVEL SERVICE message...
    """
    service_counts = {}
    minute_counts = Counter()
    malformed_lines = 0

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.rstrip("\n").split(" ", 4)

            if len(parts) != 5:
                malformed_lines += 1
                continue

            date_text, time_text, level, service, _message = parts

            try:
                timestamp = datetime.strptime(
                    f"{date_text} {time_text}", "%Y-%m-%d %H:%M:%S"
                )
            except ValueError:
                malformed_lines += 1
                continue

            if level not in {"ERROR", "WARNING", "INFO", "DEBUG"} or not service:
                malformed_lines += 1
                continue

            minute_key = timestamp.strftime("%Y-%m-%d %H:%M")
            minute_counts[minute_key] += 1

            if level in {"ERROR", "WARNING"}:
                counts = service_counts.setdefault(
                    service, {"ERROR": 0, "WARNING": 0}
                )
                if level == "ERROR":
                    counts["ERROR"] += 1
                else:
                    counts["WARNING"] += 1

    busiest_minute = None
    if minute_counts:
        busiest_minute = min(
            minute_counts,
            key=lambda minute: (-minute_counts[minute], minute),
        )

    return {
        "services": service_counts,
        "malformed_lines": malformed_lines,
        "busiest_minute": busiest_minute,
        "busiest_minute_count": (
            minute_counts[busiest_minute] if busiest_minute else 0
        ),
    }


def parse_billing_file(filename):
    """Read billing rows and return total cost and budget per service.

    The CSV must contain service, cost, and budget columns. If a service
    appears more than once, its costs are added and its budget is counted once.
    """
    totals = {}

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required_columns = {"service", "cost", "budget"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "billing.csv must contain service, cost, and budget columns."
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                service = row["service"].strip()
                cost = float(row["cost"])
                budget = float(row["budget"])

                if not service or cost < 0 or budget < 0:
                    raise ValueError
            except (TypeError, ValueError, AttributeError):
                raise ValueError(
                    f"Invalid billing record on row {row_number}."
                ) from None

            if service not in totals:
                totals[service] = {"cost": 0.0, "budget": budget}
            elif abs(totals[service]["budget"] - budget) > 0.005:
                raise ValueError(
                    f"Inconsistent budget for service '{service}'."
                )

            totals[service]["cost"] += cost

    return totals
