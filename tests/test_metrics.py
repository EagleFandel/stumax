import unittest

from stumax_os.metrics import summarize_attempts, summarize_by_module


class AttemptMetricsTests(unittest.TestCase):
    def test_seen_items_do_not_count_as_transfer(self):
        rows = [
            {
                "is_correct": "1",
                "is_unseen": "0",
                "is_delayed": "1",
                "seconds": "60",
                "confidence_0_100": "90",
            },
            {
                "is_correct": "1",
                "is_unseen": "1",
                "is_delayed": "1",
                "seconds": "80",
                "confidence_0_100": "70",
            },
            {
                "is_correct": "0",
                "is_unseen": "1",
                "is_delayed": "1",
                "seconds": "100",
                "confidence_0_100": "90",
            },
        ]
        summary = summarize_attempts(rows)
        self.assertEqual(3, summary["attempts"])
        self.assertEqual(0.5, summary["delayed_unseen_accuracy"])
        self.assertEqual(0.5, summary["high_confidence_error_rate"])
        self.assertEqual(80.0, summary["median_seconds"])

    def test_legacy_reading_metrics_keep_unknown_keys_out_of_denominators(self):
        base = {
            "is_unseen": "1",
            "is_delayed": "1",
            "seconds": "60",
            "confidence_0_100": "90",
        }
        rows = [
            {**base, "key_status": "official", "is_correct": "1"},
            {**base, "key_status": "third_party", "is_correct": "0"},
            {**base, "key_status": "unknown", "is_correct": ""},
        ]
        summary = summarize_attempts(rows)
        self.assertEqual(0.5, summary["accuracy"])
        self.assertEqual(1.0, summary["validation_eligible_accuracy"])
        self.assertEqual(0.0, summary["third_party_practice_accuracy"])
        self.assertEqual(1, summary["unknown_key_attempts"])
        self.assertEqual(
            {"official": 1, "third_party": 1, "unknown": 1},
            summary["key_status_counts"],
        )

    def test_grouped_metrics_support_objective_and_subjective_modules(self):
        rows = [
            {
                "module": "reading", "is_correct": 1, "score_rate": None,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 90,
                "seconds": 60, "error_stage": "", "key_status": "official"
            },
            {
                "module": "reading", "is_correct": 0, "score_rate": None,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 90,
                "seconds": 100, "error_stage": "INFER",
                "key_status": "human_adjudicated"
            },
            {
                "module": "writing", "is_correct": None, "score_rate": 0.8,
                "is_unseen": True, "is_delayed": False, "confidence_0_100": 70,
                "seconds": 1200, "error_stage": "TASK",
                "key_status": "human_adjudicated"
            },
        ]
        summary = summarize_by_module(rows)
        self.assertEqual(0.5, summary["reading"]["accuracy"])
        self.assertEqual(0.5, summary["reading"]["delayed_unseen_accuracy"])
        self.assertEqual(0.5, summary["reading"]["high_confidence_error_rate"])
        self.assertEqual({"INFER": 1}, summary["reading"]["error_stage_counts"])
        self.assertEqual(0.8, summary["writing"]["score_rate"])

    def test_answer_authority_is_reported_in_separate_denominators(self):
        rows = [
            {
                "module": "reading", "is_correct": 1, "score_rate": None,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 90,
                "seconds": 60, "error_stage": "", "key_status": "official"
            },
            {
                "module": "reading", "is_correct": 0, "score_rate": None,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 90,
                "seconds": 80, "error_stage": "INFER",
                "key_status": "human_adjudicated"
            },
            {
                "module": "reading", "is_correct": 1, "score_rate": None,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 80,
                "seconds": 70, "error_stage": "", "key_status": "third_party"
            },
            {
                "module": "reading", "is_correct": None, "score_rate": None,
                "is_unseen": True, "is_delayed": False, "confidence_0_100": 60,
                "seconds": 50, "error_stage": "LOCATE", "key_status": "unknown"
            },
        ]
        summary = summarize_by_module(rows)["reading"]
        self.assertEqual(2 / 3, summary["accuracy"])
        self.assertEqual(0.5, summary["validation_eligible_accuracy"])
        self.assertEqual(
            0.5, summary["validation_eligible_delayed_unseen_accuracy"]
        )
        self.assertEqual(1.0, summary["third_party_practice_accuracy"])
        self.assertEqual(1, summary["unknown_key_attempts"])
        self.assertEqual(
            {
                "human_adjudicated": 1,
                "official": 1,
                "third_party": 1,
                "unknown": 1,
            },
            summary["key_status_counts"],
        )
        self.assertIn(
            "third-party rows are practice-only and reported separately",
            summary["warnings"],
        )
        self.assertIn(
            "unknown-key rows are unscored and excluded from score denominators",
            summary["warnings"],
        )

    def test_scored_attempt_authority_is_reported_separately(self):
        rows = [
            {
                "module": "writing", "is_correct": None, "score_rate": 0.5,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 70,
                "seconds": 900, "error_stage": "TASK",
                "key_status": "human_adjudicated"
            },
            {
                "module": "writing", "is_correct": None, "score_rate": 0.9,
                "is_unseen": True, "is_delayed": True, "confidence_0_100": 80,
                "seconds": 1000, "error_stage": "LANGUAGE",
                "key_status": "third_party"
            },
        ]
        summary = summarize_by_module(rows)["writing"]
        self.assertEqual(0.7, summary["score_rate"])
        self.assertEqual(0.5, summary["validation_eligible_score_rate"])
        self.assertEqual(0.9, summary["third_party_practice_score_rate"])
        self.assertIn(
            "third-party rows are practice-only and reported separately",
            summary["warnings"],
        )


if __name__ == "__main__":
    unittest.main()
