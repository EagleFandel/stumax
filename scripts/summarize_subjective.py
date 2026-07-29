#!/usr/bin/env python3
import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stumax_os.rubrics import (
    parse_review_rows,
    summarize_reviews,
    validate_review_headers,
)


def main(path: str) -> int:
    review_path = Path(path)
    rubric_path = PROJECT_ROOT / "data/rubrics/rubrics.json"
    try:
        rubrics = json.loads(rubric_path.read_text(encoding="utf-8"))
        with review_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            fieldnames = reader.fieldnames or []
    except (OSError, json.JSONDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    errors = validate_review_headers(fieldnames)
    parsed, row_errors = parse_review_rows(rows, rubrics)
    errors.extend(row_errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            summarize_reviews(parsed),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            "usage: summarize_subjective.py <subjective-reviews.csv>",
            file=sys.stderr,
        )
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
