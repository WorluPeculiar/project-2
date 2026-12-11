# Log & Cost Analyzer

A Python command-line application that reads application logs and cloud/service billing records, summarizes operational alerts, compares service costs with budgets, and exports reports in JSON and CSV formats.

## Features

- Reads timestamped application log records.
- Counts `ERROR` and `WARNING` events for each service.
- Skips malformed log records and reports how many were skipped.
- Finds the busiest minute using all valid log levels (`ERROR`, `WARNING`, `INFO`, and `DEBUG`).
- Aggregates billing costs by service using decimal arithmetic.
- Checks each service's total cost against its budget.
- Displays readable terminal tables with `tabulate`.
- Writes a machine-readable `report.json` and spreadsheet-friendly `report.csv`.
- Returns a non-zero exit status and a helpful message for invalid inputs or file errors.

## Requirements

- Python 3.10 or newer (CI is tested on Python 3.12).
- The dependency listed in `requirements.txt`.

## Project structure

```text
project-2/
├── .github/
│   └── workflows/
│       └── python-tests.yml
├── tests/
│   └── test_analyzer.py
├── .gitignore
├── app.log
├── billing.csv
├── main.py
├── parsers.py
├── report.py
├── requirements.txt
└── README.md
```

## Setup

Clone the repository and move into the project directory. Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```powershell
.venv\\Scripts\\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

## Run the analyzer

Pass the log file first and the billing CSV second:

```bash
python main.py app.log billing.csv
```

The application prints a log summary and a billing summary. It then creates `report.json` and `report.csv` in the current working directory. These output files are generated when the program runs and are not committed to the repository.

You can also supply different input paths:

```bash
python main.py path/to/application.log path/to/service-billing.csv
```

## Input file formats

### Log file

Each valid record must contain five parts:

```text
YYYY-MM-DD HH:MM:SS LEVEL SERVICE message
```

Example:

```text
2026-12-11 09:00:01 ERROR web Database connection failed
2026-12-11 09:00:10 WARNING web Slow response detected
2026-12-11 09:00:20 INFO auth Login successful
```

Supported levels are `ERROR`, `WARNING`, `INFO`, and `DEBUG`. All valid records count toward the busiest-minute calculation; only `ERROR` and `WARNING` are included in the per-service alert totals. Invalid records are skipped and counted.

### Billing CSV

The CSV must contain these column names:

| Column | Meaning |
|---|---|
| `service` | Service name |
| `cost` | Cost for this billing row |
| `budget` | Budget assigned to the service |

Example:

```csv
service,cost,budget
platform,1646.15,2050.00
data,1700.80,1500.00
```

If a service appears on multiple rows, the costs are added together. Its budget must be the same on every row. Costs and budgets must be finite, non-negative numbers.

## Output

- `report.json`: includes the malformed-line count, busiest minute, event count, and each service's error count, warning count, total cost, budget, and over-budget status.
- `report.csv`: one combined row per service with the same service-level metrics.

A service that appears only in the log or only in the billing file is still included in the combined report.

## Sample data results

The included demonstration files produce the following log counts:

| Service | ERROR | WARNING |
|---|---:|---:|
| auth | 1 | 2 |
| db | 2 | 3 |
| payments | 1 | 1 |
| web | 2 | 5 |

The sample contains **2 malformed log lines**. Its busiest minute is **2026-12-11 09:00**, with **5 valid events**.

| Service | Total cost | Budget | Over budget |
|---|---:|---:|---|
| analytics | 665.10 | 1000.00 | No |
| data | 1700.80 | 1500.00 | Yes |
| payments | 1961.05 | 1950.00 | Yes |
| platform | 1646.15 | 2050.00 | No |

> **Sample-data note:** These are demonstration inputs created for development and testing from the expected totals available during implementation. They have not been verified against the instructor's original raw input files. Replace the samples with the supplied assignment files if those files are available.

## Run tests

Run the full test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests cover sample totals, malformed records, INFO/DEBUG events, empty logs, duplicate billing rows, inconsistent budgets, invalid monetary values, report exports, and command-line errors.

## Continuous integration

GitHub Actions runs on pushes to `main` and `feature/log-cost-analyzer`, pull requests targeting `main`, and manual workflow dispatch. The workflow:

1. Sets up Python 3.12.
2. Installs project dependencies.
3. Compiles the Python modules to check syntax.
4. Runs the unit tests.
5. Executes the analyzer against the sample inputs.
6. Checks the generated JSON and CSV report contents.

See the repository's **Actions** tab for the latest run.

## Module overview

- `parsers.py`: validates and parses log and billing input files.
- `report.py`: combines parsed data, displays terminal tables, and saves output files.
- `main.py`: validates command-line arguments, coordinates the workflow, and handles errors.
- `tests/test_analyzer.py`: automated regression tests.
