#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stumax_os.attempts import parse_attempt_rows, validate_attempt_headers
from stumax_os.metrics import summarize_attempts, summarize_by_module


def main(path: str) -> int:
    try:
        with Path(path).open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            fieldnames = reader.fieldnames or []
    except (OSError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if "module" not in fieldnames:
        try:
            summary = summarize_attempts(rows)
        except (KeyError, TypeError, ValueError) as error:
            print(f"ERROR: invalid legacy attempt data: {error}", file=sys.stderr)
            return 1
        for key in sorted(summary):
            print(f"{key}: {summary[key]}")
        return 0
    errors = validate_attempt_headers(fieldnames)
    parsed, row_errors = parse_attempt_rows(rows)
    errors.extend(row_errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"attempts: {len(parsed)}")
    for module, summary in summarize_by_module(parsed).items():
        print(f"[{module}]")
        for key in sorted(summary):
            print(f"{key}: {summary[key]}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: summarize_attempts.py <attempts.csv>", file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
