from typing import Any, Dict, List, Tuple


ATTEMPT_COLUMNS = [
    "attempt_id",
    "attempted_at",
    "student_id",
    "exam_year",
    "module",
    "material_id",
    "item_id",
    "mode",
    "is_unseen",
    "is_delayed",
    "key_status",
    "is_correct",
    "score",
    "max_score",
    "confidence_0_100",
    "seconds",
    "error_stage",
    "rule_ids",
    "evidence_note",
    "next_action",
]

REQUIRED_VALUES = {
    "attempt_id",
    "attempted_at",
    "student_id",
    "exam_year",
    "module",
    "material_id",
    "item_id",
    "mode",
    "is_unseen",
    "is_delayed",
    "key_status",
    "confidence_0_100",
    "seconds",
}

KEY_STATUSES = (
    "official",
    "human_adjudicated",
    "third_party",
    "unknown",
)


def validate_attempt_headers(fieldnames: List[str]) -> List[str]:
    missing = [column for column in ATTEMPT_COLUMNS if column not in fieldnames]
    return [f"missing attempt columns: {', '.join(missing)}"] if missing else []


def _integer(value: str, field: str, row_number: int, errors: List[str]) -> Any:
    try:
        return int(value)
    except (TypeError, ValueError):
        errors.append(f"row {row_number}: {field} must be an integer")
        return None


def _number(value: str, field: str, row_number: int, errors: List[str]) -> Any:
    try:
        return float(value)
    except (TypeError, ValueError):
        errors.append(f"row {row_number}: {field} must be a number")
        return None


def parse_attempt_rows(
    rows: List[Dict[str, str]],
) -> Tuple[List[Dict[str, Any]], List[str]]:
    normalized: List[Dict[str, Any]] = []
    errors: List[str] = []
    seen = set()
    for row_number, source in enumerate(rows, start=2):
        row_errors: List[str] = []
        for field in REQUIRED_VALUES:
            if not str(source.get(field, "")).strip():
                row_errors.append(f"row {row_number}: {field} must not be empty")

        attempt_id = source.get("attempt_id", "")
        if attempt_id in seen:
            row_errors.append(f"row {row_number}: duplicate attempt_id: {attempt_id}")
        seen.add(attempt_id)

        booleans: Dict[str, Any] = {}
        for field in ("is_unseen", "is_delayed"):
            value = source.get(field, "")
            if value not in {"0", "1"}:
                row_errors.append(f"row {row_number}: {field} must be 0 or 1")
                booleans[field] = None
            else:
                booleans[field] = value == "1"

        is_correct_value = source.get("is_correct", "")
        if is_correct_value not in {"", "0", "1"}:
            row_errors.append(f"row {row_number}: is_correct must be empty, 0, or 1")
            is_correct = None
        else:
            is_correct = int(is_correct_value) if is_correct_value else None

        exam_year = _integer(
            source.get("exam_year", ""), "exam_year", row_number, row_errors
        )
        confidence = _integer(
            source.get("confidence_0_100", ""),
            "confidence_0_100",
            row_number,
            row_errors,
        )
        if confidence is not None and not 0 <= confidence <= 100:
            row_errors.append(
                f"row {row_number}: confidence_0_100 must be between 0 and 100"
            )
        seconds = _integer(source.get("seconds", ""), "seconds", row_number, row_errors)
        if seconds is not None and seconds < 0:
            row_errors.append(f"row {row_number}: seconds must not be negative")

        score_text = source.get("score", "")
        max_score_text = source.get("max_score", "")
        score = None
        max_score = None
        if bool(score_text) != bool(max_score_text):
            row_errors.append(f"row {row_number}: score and max_score must be provided together")
        elif score_text and max_score_text:
            score = _number(score_text, "score", row_number, row_errors)
            max_score = _number(max_score_text, "max_score", row_number, row_errors)
            if max_score is not None and max_score <= 0:
                row_errors.append(f"row {row_number}: max_score must be greater than 0")
            if (
                score is not None
                and max_score is not None
                and max_score > 0
                and not 0 <= score <= max_score
            ):
                row_errors.append(f"row {row_number}: score must be between 0 and max_score")

        key_status = source.get("key_status", "")
        if key_status not in KEY_STATUSES:
            row_errors.append(
                f"row {row_number}: key_status must be "
                f"{', '.join(KEY_STATUSES[:-1])}, or {KEY_STATUSES[-1]}"
            )

        declares_result = any(
            str(value).strip()
            for value in (is_correct_value, score_text, max_score_text)
        )
        if key_status == "unknown" and declares_result:
            row_errors.append(
                f"row {row_number}: unknown key_status cannot declare "
                "correctness or score"
            )
        elif key_status != "unknown" and is_correct is None and score is None:
            row_errors.append(
                f"row {row_number}: provide is_correct or score and max_score"
            )

        if row_errors:
            errors.extend(dict.fromkeys(row_errors))
            continue

        normalized.append(
            {
                **source,
                "exam_year": exam_year,
                "is_unseen": booleans["is_unseen"],
                "is_delayed": booleans["is_delayed"],
                "is_correct": is_correct,
                "score": score,
                "max_score": max_score,
                "score_rate": score / max_score if score is not None else None,
                "confidence_0_100": confidence,
                "seconds": seconds,
                "rule_ids": [
                    value.strip()
                    for value in source.get("rule_ids", "").split(";")
                    if value.strip()
                ],
            }
        )
    return normalized, errors
