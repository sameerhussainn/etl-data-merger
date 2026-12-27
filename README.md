# ETL Data Merger

A small Python ETL tool that merges CSV files with **different schemas** into one clean, deduplicated output, with validation and a summary report.

> Personal showcase project by Sameer Hussain (Vienna, TU Wien M.Sc.). Built from scratch on fictional sample data — no employer/client code or data. Standard library only, no dependencies.

## Problem
Exports from different systems rarely agree on column names (`email` vs `email_address`, `name` vs `full_name`), contain duplicates, and include rows missing required fields. Merging them by hand is slow and error-prone.

## Stack
Python 3.10+ · standard library only (`csv`, `json`, `argparse`) · `unittest`

## Run
```bash
python3 src/etl_merger.py data/customers_a.csv data/customers_b.csv \
  --mapping data/mapping.json --out merged.csv --report report.json
```

Options: `--key email` (dedupe key fields, comma-separated), `--required name,email` (rows missing these are rejected and counted).

## Example output
```json
{"rows_read": 6, "rows_written": 3, "rows_rejected_missing_required": 1, "rows_deduplicated": 2}
```
`merged.csv`:
```csv
email,name,city
anna@example.com,Anna Example,Vienna
ben@example.com,Ben Example,Graz
clara@example.com,Clara Example,Salzburg
```

## Architecture
- **Extract** — stream each CSV with `csv.DictReader` (handles BOM via `utf-8-sig`)
- **Transform** — per-file schema mapping from JSON, whitespace normalisation, required-field validation
- **Dedupe** — case-insensitive key set, first occurrence wins
- **Load** — stable column order (key/required first), merged CSV + JSON summary report

## Tests
```bash
python3 -m unittest discover -s tests -v   # 4 tests
```

## What it demonstrates
ETL pipeline design, schema mapping, data validation, deduplication, CLI tooling and testable, dependency-free Python.

## Licence
MIT
