"""Input parsing helpers for the Log & Cost Analyzer."""

import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation


def parse_log_file(filename):
    """Count ERROR/WARNING events by service and find the busiest minute.

    Expected record format:
        YYYY-MM-DD HH:MM:SS LEVEL SERVICE message...

    Valid levels are ERROR, WARNING, INFO, and DEBUG. Every valid record
    contributes to the busiest-minute count; only ERROR and WARNING records
    contribute to the service-level alert totals. Invalid lines are skipped.
    """
    service_counts = {}
    minute_counts = Counter()
    malformed_lines = 0

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.strip().split(maxsplit=4)
            if len(parts) != 5:
                malformed_lines += 1
                continue

            date_text, time_text, level, service, message = parts
            try:
                timestamp = datetime.strptime(
                    f"{date_text} {time_text}", "%Y-%m-%d %H:%M:%S"
                )
            except ValueError:
                malformed_lines += 1
                continue

            if level not in {"ERROR", "WARNING", "INFO", "DEBUG"}:
                malformed_lines += 1
                continue

            if not service or not message:
                malformed_lines += 1
                continue

            minute_key = timestamp.strftime("%Y-%m-%d %H:%M")
            minute_counts[minute_key] += 1

            if level in {"ERROR", "WARNING"}:
                counts = service_counts.setdefault(
                    service, {"ERROR": 0, "WARNING": 0}
                )
                counts[level] += 1

    # Resolve ties consistently by choosing the earliest minute.
    busiest_minute = (
        min(minute_counts, key=lambda minute: (-minute_counts[minute], minute))
        if minute_counts else None
    )

    return {
        "services": service_counts,
        "malformed_lines": malformed_lines,
        "busiest_minute": busiest_minute,
        "busiest_minute_count": (
            minute_counts[busiest_minute] if busiest_minute else 0
        ),
    }


def _parse_money(value, row_number, field_name):
    """Convert a CSV money value to a finite, non-negative Decimal."""
    try:
        amount = Decimal(value.strip())
    except (AttributeError, InvalidOperation, ValueError):
        raise ValueError(
            f"Invalid {field_name} on billing row {row_number}."
        ) from None

    if not amount.is_finite() or amount < 0:
        raise ValueError(
            f"Invalid {field_name} on billing row {row_number}: "
            "amount must be finite and non-negative."
        )
    return amount


def parse_billing_file(filename):
    """Aggregate billing costs per service using exact decimal arithmetic.

    The CSV must contain service, cost, and budget columns. Repeated service
    rows have their costs added, while their budget must remain consistent.
    """
    totals = {}

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required_columns = {"service", "cost", "budget"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "Billing CSV must contain service, cost, and budget columns."
            )

        for row_number, row in enumerate(reader, start=2):
            service = (row.get("service") or "").strip()
            if not service:
                raise ValueError(
                    f"Invalid service on billing row {row_number}."
                )

            cost = _parse_money(row.get("cost"), row_number, "cost")
            budget = _parse_money(row.get("budget"), row_number, "budget")

            if service not in totals:
                totals[service] = {"cost": Decimal("0"), "budget": budget}
            elif totals[service]["budget"] != budget:
                raise ValueError(
                    f"Inconsistent budget for service '{service}'."
                )

            totals[service]["cost"] += cost

    return totals
