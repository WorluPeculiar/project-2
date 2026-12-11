# Project 2 Final Report: Log & Cost Analyzer

## 1. Project overview

The Log & Cost Analyzer is a Python command-line application that processes application log records and service billing data. It produces an operational summary of application errors and warnings, identifies the busiest minute in the log, compares service spending with assigned budgets, and exports the combined results as JSON and CSV files.

## 2. Objectives

The project was designed to:

1. Read and validate timestamped application log records.
2. Count ERROR and WARNING events for each service.
3. Skip malformed log records while keeping a count of rejected lines.
4. identify the busiest minute from all valid log events.
5. Read billing data and aggregate costs by service.
6. Compare each service's total cost with its budget.
7. Display readable summaries and generate JSON and CSV reports.
8. Handle missing files and invalid input with clear messages and a non-zero exit status.

## 3. Implementation

The application is divided into three main modules:

| File | Responsibility |
|---|---|
| `main.py` | Checks command-line arguments and input files, coordinates processing, displays results, and saves reports. |
| `parsers.py` | Validates log records and billing CSV rows, counts log events, finds the busiest minute, and aggregates service costs. |
| `report.py` | Combines parsed data, displays terminal tables, and writes JSON and CSV output. |

The project also includes:

- `app.log` and `billing.csv`: demonstration input files.
- `tests/test_analyzer.py`: automated unit and command-line tests.
- `.github/workflows/python-tests.yml`: automated checks using GitHub Actions.
- `requirements.txt`: the external `tabulate` dependency.

## 4. Improvements made during review

The implementation was reviewed and strengthened in the following areas:

- **More reliable money calculations:** Billing values are parsed with Python's `Decimal` type rather than binary floating-point arithmetic.
- **Input validation:** Blank services, invalid numeric values, negative amounts, non-finite amounts, unsupported log levels, and invalid timestamps are rejected or counted as malformed as appropriate.
- **Duplicate billing rows:** Costs for a repeated service are added together, while inconsistent budgets for that service produce a clear validation error.
- **Busiest-minute tie handling:** If two minutes have the same event count, the earlier minute is selected consistently.
- **Accurate budget status:** The over-budget decision uses the original decimal values before display rounding.
- **Safer command-line behavior:** File and report-writing errors are caught and reported with exit status 1.
- **Expanded tests and documentation:** Edge cases, output files, and command-line errors are covered, and setup/input/output instructions are documented.

## 5. Demonstration results

The included demonstration files produce these log totals:

| Service | ERROR | WARNING |
|---|---:|---:|
| auth | 1 | 2 |
| db | 2 | 3 |
| payments | 1 | 1 |
| web | 2 | 5 |

- Malformed log lines skipped: **2**
- Busiest minute: **2026-12-11 09:00**
- Events in busiest minute: **5**

Billing analysis:

| Service | Total cost | Budget | Status |
|---|---:|---:|---|
| analytics | 665.10 | 1000.00 | Within budget |
| data | 1700.80 | 1500.00 | Over budget |
| payments | 1961.05 | 1950.00 | Over budget |
| platform | 1646.15 | 2050.00 | Within budget |

The application creates:

- `report.json` for structured, machine-readable results.
- `report.csv` for spreadsheet use and further analysis.

## 6. Testing and validation

The automated test suite checks:

- Expected log counts and malformed-line totals from the demonstration file.
- INFO and DEBUG records in busiest-minute calculations.
- Invalid dates, unsupported levels, blank lines, and empty log files.
- Billing totals and duplicate service rows.
- Rejection of inconsistent budgets, negative amounts, and non-finite amounts.
- Budget comparisons where rounding could otherwise hide a small overrun.
- JSON and CSV report creation and content.
- Missing input files and incorrect command-line argument counts.

GitHub Actions is configured to compile the Python modules, run the unit tests, execute the application, and validate the generated JSON and CSV output on pushes and pull requests.

**Validation scope:** The demonstration input files were created during implementation from expected totals available in the project conversation. They were not compared with the instructor's original raw input files. Therefore, successful tests establish that the implementation works against the included demonstration data and tested edge cases; they do not establish that the sample files are identical to the instructor's source data.

## 7. How to run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python main.py app.log billing.csv
```

Run the automated tests:

```bash
python -m unittest discover -s tests -v
```

## 8. Conclusion

The Log & Cost Analyzer implements the required log parsing, service-level error and warning counts, billing aggregation, budget comparison, terminal summaries, and JSON/CSV exports. Review improvements strengthened monetary accuracy, input validation, error handling, test coverage, and project documentation.

The project is ready for review against the assignment requirements using the included demonstration inputs. Before final academic submission, the demonstration files should be replaced or checked against the original assignment data if those source files are supplied.
