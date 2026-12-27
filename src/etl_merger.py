#!/usr/bin/env python3
"""Merge CSV files with different schemas into one clean, deduplicated CSV.

Personal showcase project (stdlib only). No external services, no API keys.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path


def load_mapping(path: str | None) -> dict[str, dict[str, str]]:
    """Mapping JSON: {source_filename: {source_column: target_column}}."""
    if not path:
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def normalise(value: str | None) -> str:
    return (value or "").strip()


def merge_files(
    inputs: list[str],
    mapping: dict[str, dict[str, str]],
    key_fields: list[str],
    required_fields: list[str],
) -> tuple[list[dict[str, str]], list[str], dict]:
    rows: list[dict[str, str]] = []
    seen: set[tuple[str, ...]] = set()
    columns: list[str] = []
    stats = Counter()

    for input_path in inputs:
        file_map = mapping.get(Path(input_path).name, {})
        with open(input_path, newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                stats["files_skipped_empty"] += 1
                continue
            for raw in reader:
                stats["rows_read"] += 1
                row = {}
                for src_col, value in raw.items():
                    if src_col is None:
                        continue
                    target = file_map.get(src_col.strip(), src_col.strip())
                    row[target] = normalise(value)
                    if target not in columns:
                        columns.append(target)

                if any(not row.get(f) for f in required_fields):
                    stats["rows_rejected_missing_required"] += 1
                    continue

                key = tuple(row.get(f, "").lower() for f in key_fields) if key_fields else tuple(sorted(row.items()))
                if key in seen:
                    stats["rows_deduplicated"] += 1
                    continue
                seen.add(key)
                rows.append(row)
                stats["rows_written"] += 1

    # Stable column order: key/required fields first, then the rest as seen.
    ordered = list(dict.fromkeys(c for c in key_fields + required_fields if c in columns))
    ordered += [c for c in columns if c not in ordered]
    return rows, ordered, dict(stats)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Merge CSVs with schema mapping, dedupe and validation.")
    p.add_argument("inputs", nargs="+", help="Input CSV files")
    p.add_argument("--mapping", help="JSON schema-mapping file")
    p.add_argument("--key", default="email", help="Comma-separated dedupe key fields (default: email)")
    p.add_argument("--required", default="name,email", help="Comma-separated required fields")
    p.add_argument("--out", default="merged.csv", help="Output CSV path")
    p.add_argument("--report", help="Optional JSON summary report path")
    args = p.parse_args(argv)

    key_fields = [f.strip() for f in args.key.split(",") if f.strip()]
    required = [f.strip() for f in args.required.split(",") if f.strip()]
    rows, columns, stats = merge_files(args.inputs, load_mapping(args.mapping), key_fields, required)

    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({c: row.get(c, "") for c in columns})

    summary = {"inputs": args.inputs, "output": args.out, "columns": columns, **stats}
    print(json.dumps(summary, indent=2))
    if args.report:
        Path(args.report).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
