# SQL & Python Reconciliation

A small practice project using made-up (synthetic) staff numbers. It shows how to check data before publishing a report—catching duplicate records, invalid FTE values, and mismatches between raw data and summary tables.

## What is inside

- `sql/reconcile_headcount.sql` — A SQL query that compares raw staging headcount and FTE against a summary table.
- `src/generate_synthetic_data.py` — A Python script that creates a small local test database with an intentional mismatch.
- `src/run_reconciliation.py` — A Python script that runs the checks and writes a report to `reports/reconciliation.md`.
- `databricks/bronze_to_silver_reconciliation.py` — Reference PySpark reconciliation sketch (synthetic data; not executed by the local SQLite runner).

## How to run it on your computer

1. Open a terminal in this folder.
2. Run: `python src/generate_synthetic_data.py`
3. Run: `python src/run_reconciliation.py`

## Note

All data in this repository is synthetic (made up for demonstration).
