#!/usr/bin/env python3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stumax_os.validation import validate_repository


def main() -> int:
    root = Path.cwd()
    errors = validate_repository(root)
    if (root / "data/release.json").is_file():
        from stumax_os.release import EXPECTED_RELEASE_VERSION, audit_release

        errors.extend(audit_release(root, EXPECTED_RELEASE_VERSION))
    errors = sorted(set(errors))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Content validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
