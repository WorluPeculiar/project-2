# Log & Cost Analyzer

A Python command-line project that analyses application logs and billing records, displays service-level summaries, and exports JSON and CSV reports.

## Assignment requirements

- Run with two input paths: `python main.py app.log billing.csv`.
- Parse application log records and skip malformed lines while counting them.
- Count `ERROR` and `WARNING` records by service.
- Aggregate billing costs by service and compare each total with its budget.
- Display readable terminal tables using `tabulate`.
- Generate `report.json` and `report.csv`.
- Return a clear error and exit with status 1 when an input file is missing.
- Stretch goal: identify the busiest minute in the log.

## Expected validation totals

### Log counts

| Service | ERROR | WARNING |
|---|---:|---:|
| web | 2 | 5 |
| db | 2 | 3 |
| auth | 1 | 2 |
| payments | 1 | 1 |

Malformed lines skipped: **2**

### Billing totals

| Service | Total cost | Budget | Over budget |
|---|---:|---:|---|
| platform | 1646.15 | 2050.00 | No |
| data | 1700.80 | 1500.00 | Yes |
| analytics | 665.10 | 1000.00 | No |
| payments | 1961.05 | 1950.00 | Yes |

## Planned project structure

```text
project-2/
├── .github/workflows/python-tests.yml
├── .gitignore
├── requirements.txt
├── parsers.py
├── report.py
├── main.py
├── app.log
├── billing.csv
└── README.md
```

## Implementation backlog

1. Create the Python project structure and dependency file.
2. Implement safe log parsing, malformed-line counting, and busiest-minute analysis.
3. Implement billing CSV parsing and per-service cost aggregation.
4. Build report formatting and JSON/CSV export.
5. Add command-line argument and missing-file handling.
6. Add automated tests for expected counts, totals, malformed rows, and output files.
7. Document setup, execution, and expected results.

## Setup and execution

```bash
python -m venv .venv
```

Activate the virtual environment, then install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
python main.py app.log billing.csv
```

Generated reports are written to the current working directory.
