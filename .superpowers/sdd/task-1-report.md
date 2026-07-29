# Task 1 Report: Repository Validation Foundation

## Implementation Summary

Implemented the source-registry validation foundation for the Shanghai Gaokao English OS reading pilot.

- Added `validate_repository(root: Path) -> List[str]` for source registry presence, required-field, duplicate-ID, source-tier, and unknown-license redistribution checks.
- Added the repository-root CLI validator with exit code `0` on valid content and `1` on validation errors.
- Added private-material ignore rules while retaining the existing `.worktrees/` rule.
- Added a tracked placeholder for `private/materials/`.

## TDD Evidence

### RED

Command:

```bash
python3 -m unittest tests.test_validation -v
```

Result before implementation: failed as expected with `ModuleNotFoundError: No module named 'stumax_os'` when importing `stumax_os.validation`.

### GREEN

Command:

```bash
python3 -m unittest tests.test_validation -v
```

Result after implementation: exit code `0`; all 3 tests passed.

## Verification Commands and Results

```bash
python3 -m unittest tests.test_validation -v
```

Exit code `0`; 3 tests passed.

```bash
python3 -m unittest discover -v
```

Exit code `0`; 3 tests passed.

```bash
git diff --check
```

Exit code `0`; no whitespace errors.

## Files Changed

- `.gitignore`
- `stumax_os/__init__.py`
- `stumax_os/validation.py`
- `scripts/validate_content.py`
- `tests/__init__.py`
- `tests/test_validation.py`
- `private/materials/.gitkeep`

## Self-Review

- Confirmed the registry path and returned error strings match the task brief exactly.
- Confirmed duplicate IDs and unsafe unknown-license redistribution are rejected.
- Confirmed the supplied valid records do not produce unrelated validation errors.
- Confirmed `.worktrees/` remains in `.gitignore`.
- Confirmed no files outside Task 1 and its required report were changed.

## Concerns

None. The validator intentionally lets malformed JSON and non-list JSON surface as native Python errors because the task brief specifies only the listed validation rules.

## Review Fix

Root review found that direct execution with `python3 scripts/validate_content.py` failed before validation because Python placed `scripts/`, not the repository root, on `sys.path`.

- Added `test_cli_can_be_run_as_a_script` to exercise the documented command through a subprocess.
- Added the repository root to the CLI entry point's import path before importing `stumax_os`.
- Covering command: `python3 -m unittest tests.test_validation -v`.
- Result: 4/4 tests passed with clean output.
- Manual command: `python3 scripts/validate_content.py`.
- Result: reached validation and exited `1` with the expected missing-registry error.
