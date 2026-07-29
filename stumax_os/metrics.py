from statistics import median
from collections import Counter
from typing import Any, Dict, List

from stumax_os.attempts import KEY_STATUSES


VALIDATION_ELIGIBLE_KEY_STATUSES = {"official", "human_adjudicated"}


def summarize_attempts(rows: List[Dict[str, str]]) -> Dict[str, Any]:
    objective = [row for row in rows if row.get("is_correct") in {"0", "1"}]
    delayed_unseen = [
        row
        for row in objective
        if row["is_unseen"] == "1" and row["is_delayed"] == "1"
    ]
    high_confidence = [
        row for row in objective if int(row["confidence_0_100"]) >= 80
    ]
    validation_eligible = [
        row
        for row in objective
        if row.get("key_status") in VALIDATION_ELIGIBLE_KEY_STATUSES
    ]
    validation_transfer = [
        row
        for row in validation_eligible
        if row["is_unseen"] == "1" and row["is_delayed"] == "1"
    ]
    third_party = [
        row for row in objective if row.get("key_status") == "third_party"
    ]
    key_statuses = Counter(row.get("key_status", "unknown") for row in rows)
    return {
        "attempts": len(rows),
        "accuracy": (
            sum(int(row["is_correct"]) for row in objective) / len(objective)
            if objective
            else 0.0
        ),
        "validation_eligible_accuracy": (
            sum(int(row["is_correct"]) for row in validation_eligible)
            / len(validation_eligible)
            if validation_eligible
            else 0.0
        ),
        "third_party_practice_accuracy": (
            sum(int(row["is_correct"]) for row in third_party) / len(third_party)
            if third_party
            else 0.0
        ),
        "delayed_unseen_accuracy": (
            sum(int(row["is_correct"]) for row in delayed_unseen)
            / len(delayed_unseen)
            if delayed_unseen
            else 0.0
        ),
        "high_confidence_error_rate": (
            sum(1 - int(row["is_correct"]) for row in high_confidence)
            / len(high_confidence)
            if high_confidence
            else 0.0
        ),
        "validation_eligible_delayed_unseen_accuracy": (
            sum(int(row["is_correct"]) for row in validation_transfer)
            / len(validation_transfer)
            if validation_transfer
            else 0.0
        ),
        "median_seconds": (
            float(median(int(row["seconds"]) for row in rows)) if rows else 0.0
        ),
        "key_status_counts": {
            status: key_statuses[status]
            for status in KEY_STATUSES
            if key_statuses[status]
        },
        "unknown_key_attempts": key_statuses["unknown"],
    }


def summarize_by_module(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    result: Dict[str, Dict[str, Any]] = {}
    for module in sorted({row["module"] for row in rows}):
        module_rows = [row for row in rows if row["module"] == module]
        objective = [row for row in module_rows if row["is_correct"] is not None]
        scored = [row for row in module_rows if row["score_rate"] is not None]
        validation_eligible = [
            row
            for row in objective
            if row.get("key_status") in VALIDATION_ELIGIBLE_KEY_STATUSES
        ]
        third_party = [
            row for row in objective if row.get("key_status") == "third_party"
        ]
        validation_scored = [
            row
            for row in scored
            if row.get("key_status") in VALIDATION_ELIGIBLE_KEY_STATUSES
        ]
        third_party_scored = [
            row for row in scored if row.get("key_status") == "third_party"
        ]
        key_statuses = Counter(
            row.get("key_status", "unknown") for row in module_rows
        )
        transfer = [
            row
            for row in objective
            if row["is_unseen"] and row["is_delayed"]
        ]
        high_confidence = [
            row for row in objective if row["confidence_0_100"] >= 80
        ]
        validation_transfer = [
            row
            for row in validation_eligible
            if row["is_unseen"] and row["is_delayed"]
        ]
        validation_high_confidence = [
            row
            for row in validation_eligible
            if row["confidence_0_100"] >= 80
        ]
        stages = Counter(
            row["error_stage"] for row in module_rows if row.get("error_stage")
        )
        warnings = []
        if not objective and not scored:
            warnings.append("no scorable rows")
        if objective and not validation_eligible:
            warnings.append("no validation-eligible objective rows")
        if third_party or third_party_scored:
            warnings.append(
                "third-party rows are practice-only and reported separately"
            )
        if key_statuses.get("unknown"):
            warnings.append(
                "unknown-key rows are unscored and excluded from score denominators"
            )
        result[module] = {
            "attempts": len(module_rows),
            "accuracy": (
                sum(row["is_correct"] for row in objective) / len(objective)
                if objective
                else 0.0
            ),
            "score_rate": (
                sum(row["score_rate"] for row in scored) / len(scored)
                if scored
                else 0.0
            ),
            "validation_eligible_score_rate": (
                sum(row["score_rate"] for row in validation_scored)
                / len(validation_scored)
                if validation_scored
                else 0.0
            ),
            "third_party_practice_score_rate": (
                sum(row["score_rate"] for row in third_party_scored)
                / len(third_party_scored)
                if third_party_scored
                else 0.0
            ),
            "validation_eligible_accuracy": (
                sum(row["is_correct"] for row in validation_eligible)
                / len(validation_eligible)
                if validation_eligible
                else 0.0
            ),
            "third_party_practice_accuracy": (
                sum(row["is_correct"] for row in third_party) / len(third_party)
                if third_party
                else 0.0
            ),
            "delayed_unseen_accuracy": (
                sum(row["is_correct"] for row in transfer) / len(transfer)
                if transfer
                else 0.0
            ),
            "high_confidence_error_rate": (
                sum(1 - row["is_correct"] for row in high_confidence)
                / len(high_confidence)
                if high_confidence
                else 0.0
            ),
            "validation_eligible_delayed_unseen_accuracy": (
                sum(row["is_correct"] for row in validation_transfer)
                / len(validation_transfer)
                if validation_transfer
                else 0.0
            ),
            "validation_eligible_high_confidence_error_rate": (
                sum(1 - row["is_correct"] for row in validation_high_confidence)
                / len(validation_high_confidence)
                if validation_high_confidence
                else 0.0
            ),
            "median_seconds": (
                float(median(row["seconds"] for row in module_rows))
                if module_rows
                else 0.0
            ),
            "error_stage_counts": dict(sorted(stages.items())),
            "key_status_counts": {
                status: key_statuses[status]
                for status in KEY_STATUSES
                if key_statuses[status]
            },
            "unknown_key_attempts": key_statuses["unknown"],
            "warnings": warnings,
        }
    return result
