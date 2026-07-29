import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from stumax_os.attempts import ATTEMPT_COLUMNS, parse_attempt_rows


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class AttemptParsingTests(unittest.TestCase):
    def row(self, **overrides):
        row = {
            "attempt_id": "A-1",
            "attempted_at": "2026-07-29T10:00:00+08:00",
            "student_id": "local",
            "exam_year": "2027",
            "module": "reading",
            "material_id": "M-1",
            "item_id": "I-1",
            "mode": "timed",
            "is_unseen": "1",
            "is_delayed": "0",
            "key_status": "official",
            "is_correct": "1",
            "score": "",
            "max_score": "",
            "confidence_0_100": "80",
            "seconds": "75",
            "error_stage": "",
            "rule_ids": "READ-PROMPT-001",
            "evidence_note": "P2S1",
            "next_action": "Check limits",
        }
        row.update(overrides)
        return row

    def test_valid_objective_row_is_normalized(self):
        rows, errors = parse_attempt_rows([self.row()])
        self.assertEqual([], errors)
        self.assertEqual(2027, rows[0]["exam_year"])
        self.assertEqual(True, rows[0]["is_unseen"])
        self.assertEqual(1, rows[0]["is_correct"])

    def test_subjective_row_may_use_score_without_correctness(self):
        row = self.row(module="writing", is_correct="", score="8", max_score="10")
        rows, errors = parse_attempt_rows([row])
        self.assertEqual([], errors)
        self.assertEqual(0.8, rows[0]["score_rate"])

    def test_invalid_boolean_and_confidence_are_rejected(self):
        _, errors = parse_attempt_rows(
            [self.row(is_unseen="yes", confidence_0_100="101")]
        )
        self.assertIn("row 2: is_unseen must be 0 or 1", errors)
        self.assertIn("row 2: confidence_0_100 must be between 0 and 100", errors)

    def test_score_cannot_exceed_max_score(self):
        _, errors = parse_attempt_rows(
            [self.row(is_correct="", score="11", max_score="10")]
        )
        self.assertIn("row 2: score must be between 0 and max_score", errors)

    def test_unknown_key_may_keep_an_unscored_process_record(self):
        rows, errors = parse_attempt_rows(
            [self.row(key_status="unknown", is_correct="")]
        )
        self.assertEqual([], errors)
        self.assertIsNone(rows[0]["is_correct"])
        self.assertIsNone(rows[0]["score_rate"])

    def test_key_status_is_closed_and_unknown_keys_cannot_claim_scores(self):
        _, invalid_status_errors = parse_attempt_rows(
            [self.row(key_status="teacher_guess")]
        )
        self.assertIn(
            "row 2: key_status must be official, human_adjudicated, "
            "third_party, or unknown",
            invalid_status_errors,
        )

        _, unknown_score_errors = parse_attempt_rows(
            [self.row(key_status="unknown", is_correct="1")]
        )
        self.assertIn(
            "row 2: unknown key_status cannot declare correctness or score",
            unknown_score_errors,
        )

    def test_duplicate_attempt_ids_are_rejected(self):
        row = self.row()
        _, errors = parse_attempt_rows([row, row.copy()])
        self.assertIn("row 3: duplicate attempt_id: A-1", errors)

    def test_template_columns_are_stable(self):
        self.assertEqual(20, len(ATTEMPT_COLUMNS))
        self.assertEqual("attempt_id", ATTEMPT_COLUMNS[0])
        self.assertEqual("next_action", ATTEMPT_COLUMNS[-1])

    def test_cli_reports_usage_and_missing_files_without_tracebacks(self):
        script = PROJECT_ROOT / "scripts/summarize_attempts.py"
        missing_argument = subprocess.run(
            [sys.executable, str(script)],
            cwd=PROJECT_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(2, missing_argument.returncode)
        self.assertEqual(
            "usage: summarize_attempts.py <attempts.csv>\n",
            missing_argument.stderr,
        )

        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing.csv"
            missing_file = subprocess.run(
                [sys.executable, str(script), str(missing_path)],
                cwd=directory,
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(1, missing_file.returncode)
        self.assertIn("ERROR:", missing_file.stderr)
        self.assertNotIn("Traceback", missing_file.stderr)

        with tempfile.TemporaryDirectory() as directory:
            invalid_path = Path(directory) / "legacy.csv"
            invalid_path.write_text(
                "attempt_id,attempted_at,student_id,paper_id,passage_id,item_id,"
                "mode,is_unseen,is_delayed,answer,key_status,is_correct,"
                "confidence_0_100,seconds,error_stage,rule_ids,evidence_note,"
                "next_action\n"
                "A-1,2026-07-29T10:00:00+08:00,local,P-1,PS-1,I-1,timed,"
                "1,0,A,official,1,80,not-a-number,,,Check evidence,Retry\n",
                encoding="utf-8",
            )
            invalid_legacy = subprocess.run(
                [sys.executable, str(script), str(invalid_path)],
                cwd=directory,
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(1, invalid_legacy.returncode)
        self.assertIn("ERROR: invalid legacy attempt data:", invalid_legacy.stderr)
        self.assertNotIn("Traceback", invalid_legacy.stderr)


if __name__ == "__main__":
    unittest.main()
