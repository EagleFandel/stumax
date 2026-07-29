#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stumax_os.release import EXPECTED_RELEASE_VERSION, audit_release


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit a Stumax release manifest")
    parser.add_argument(
        "--expected-version", default=EXPECTED_RELEASE_VERSION,
        help="release label that data/release.json must match",
    )
    args = parser.parse_args(argv)
    errors = audit_release(Path.cwd(), args.expected_version)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"Release audit passed: {args.expected_version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
