import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from stumax_os.rubrics import (
    SUBJECTIVE_REVIEW_COLUMNS,
    parse_review_rows,
    summarize_reviews,
    validate_review_headers,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class SubjectiveReviewTests(unittest.TestCase):
    def rubric(self):
        return {
            "id": "RUBRIC-WRITING-TRAINING-001",
            "module_id": "writing",
            "version": "2027.0.3",
            "official": False,
            "dimensions": [
                {"id": "TASK", "min_score": 0, "max_score": 4},
                {"id": "LANGUAGE", "min_score": 0, "max_score": 4},
            ],
        }

    def row(self, **overrides):
        row = {
            "review_id": "REV-1",
            "attempt_id": "ATT-1",
            "module": "writing",
            "rubric_id": "RUBRIC-WRITING-TRAINING-001",
            "rubric_version": "2027.0.3",
            "scoring_basis": "training_rubric",
            "rater_id": "RATER-A",
            "dimension": "TASK",
            "score": "3",
            "max_score": "4",
            "comment": "All prompt demands are addressed.",
            "adjudication_status": "agreed",
        }
        row.update(overrides)
        return row

    def test_headers_require_version_and_training_basis(self):
        self.assertEqual([], validate_review_headers(SUBJECTIVE_REVIEW_COLUMNS))
        errors = validate_review_headers(
            [
                column
                for column in SUBJECTIVE_REVIEW_COLUMNS
                if column not in {"rubric_version", "scoring_basis"}
            ]
        )
        self.assertEqual(
            ["missing subjective review columns: rubric_version, scoring_basis"],
            errors,
        )

    def test_two_rater_agreement_has_no_unresolved_sample(self):
        rows, errors = parse_review_rows(
            [
                self.row(),
                self.row(review_id="REV-2", rater_id="RATER-B"),
            ],
            [self.rubric()],
        )
        self.assertEqual([], errors)
        summary = summarize_reviews(rows)
        self.assertEqual(2, summary["reviews"])
        self.assertEqual(
            [
                {
                    "module": "writing",
                    "rubric_id": "RUBRIC-WRITING-TRAINING-001",
                    "rubric_version": "2027.0.3",
                    "dimension": "TASK",
                    "average_score": 3.0,
                    "max_score": 4.0,
                    "ratings": 2,
                }
            ],
            summary["dimension_averages"],
        )
        self.assertEqual([], summary["rater_disagreement"])
        self.assertEqual([], summary["unresolved_samples"])
        self.assertIsNone(summary["official_score_conversion"])

    def test_disagreement_retains_raw_scores_and_remains_unresolved(self):
        rows, errors = parse_review_rows(
            [
                self.row(adjudication_status="unresolved"),
                self.row(
                    review_id="REV-2",
                    rater_id="RATER-B",
                    score="1",
                    adjudication_status="unresolved",
                ),
            ],
            [self.rubric()],
        )
        self.assertEqual([], errors)
        summary = summarize_reviews(rows)
        self.assertEqual(["ATT-1"], summary["unresolved_samples"])
        self.assertEqual(1, len(summary["rater_disagreement"]))
        disagreement = summary["rater_disagreement"][0]
        self.assertEqual({"RATER-A": 3.0, "RATER-B": 1.0}, disagreement["scores"])
        self.assertEqual(2.0, disagreement["range"])

    def test_single_rating_is_unresolved(self):
        rows, errors = parse_review_rows(
            [self.row(adjudication_status="unresolved")], [self.rubric()]
        )
        self.assertEqual([], errors)
        self.assertEqual(["ATT-1"], summarize_reviews(rows)["unresolved_samples"])

    def test_unknown_rubric_module_dimension_and_version_are_rejected(self):
        _, errors = parse_review_rows(
            [
                self.row(review_id="REV-1", rubric_id="UNKNOWN"),
                self.row(review_id="REV-2", module="summary"),
                self.row(review_id="REV-3", dimension="CONTENT"),
                self.row(review_id="REV-4", rubric_version="2027.9.9"),
                self.row(review_id="REV-5", scoring_basis="official"),
            ],
            [self.rubric()],
        )
        self.assertIn("row 2: unknown rubric_id: UNKNOWN", errors)
        self.assertIn("row 3: module must match rubric module writing", errors)
        self.assertIn("row 4: unknown rubric dimension: CONTENT", errors)
        self.assertIn("row 5: rubric_version must be 2027.0.3", errors)
        self.assertIn("row 6: scoring_basis must be training_rubric", errors)

    def test_score_bounds_maximum_and_duplicate_rater_are_rejected(self):
        _, errors = parse_review_rows(
            [
                self.row(score="5"),
                self.row(review_id="REV-2", max_score="5"),
                self.row(review_id="REV-3"),
            ],
            [self.rubric()],
        )
        self.assertIn("row 2: score must be between 0 and 4", errors)
        self.assertIn("row 3: max_score must match rubric maximum 4", errors)
        self.assertIn(
            "row 4: duplicate rater review for ATT-1/TASK/RATER-A", errors
        )

    def test_inconsistent_or_impossible_adjudication_is_rejected(self):
        _, inconsistent = parse_review_rows(
            [
                self.row(adjudication_status="unresolved"),
                self.row(
                    review_id="REV-2",
                    rater_id="RATER-B",
                    adjudication_status="adjudicated",
                ),
            ],
            [self.rubric()],
        )
        self.assertIn(
            "ATT-1/TASK: adjudication_status must agree across raters",
            inconsistent,
        )

        _, impossible = parse_review_rows(
            [self.row(adjudication_status="adjudicated")], [self.rubric()]
        )
        self.assertIn(
            "ATT-1/TASK: adjudicated status requires at least two raters",
            impossible,
        )

    def test_empty_summary_is_deterministic_and_non_official(self):
        self.assertEqual(
            {
                "reviews": 0,
                "attempts": 0,
                "dimension_averages": [],
                "rater_disagreement": [],
                "unresolved_samples": [],
                "official_score_conversion": None,
                "status": "training_only",
            },
            summarize_reviews([]),
        )

    def test_blank_template_and_cli_work_outside_repository(self):
        template = PROJECT_ROOT / "templates/subjective-reviews.csv"
        with template.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(SUBJECTIVE_REVIEW_COLUMNS, reader.fieldnames)
            self.assertEqual([], list(reader))
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "scripts/summarize_subjective.py"),
                    str(template),
                ],
                cwd=directory,
                capture_output=True,
                text=True,
            )
        self.assertEqual(0, completed.returncode)
        self.assertEqual("", completed.stderr)
        output = json.loads(completed.stdout)
        self.assertEqual("training_only", output["status"])
        self.assertIsNone(output["official_score_conversion"])

    def test_cli_rejects_non_training_score_basis(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reviews.csv"
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=SUBJECTIVE_REVIEW_COLUMNS)
                writer.writeheader()
                writer.writerow(
                    self.row(
                        scoring_basis="official",
                        adjudication_status="unresolved",
                    )
                )
            completed = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "scripts/summarize_subjective.py"),
                    str(path),
                ],
                cwd=directory,
                capture_output=True,
                text=True,
            )
        self.assertEqual(1, completed.returncode)
        self.assertEqual("", completed.stdout)
        self.assertIn(
            "ERROR: row 2: scoring_basis must be training_rubric",
            completed.stderr,
        )


if __name__ == "__main__":
    unittest.main()
