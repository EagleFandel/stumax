from collections import defaultdict
from typing import Any, Dict, List, Tuple


SUBJECTIVE_REVIEW_COLUMNS = [
    "review_id",
    "attempt_id",
    "module",
    "rubric_id",
    "rubric_version",
    "scoring_basis",
    "rater_id",
    "dimension",
    "score",
    "max_score",
    "comment",
    "adjudication_status",
]

REQUIRED_REVIEW_VALUES = {
    "review_id",
    "attempt_id",
    "module",
    "rubric_id",
    "rubric_version",
    "scoring_basis",
    "rater_id",
    "dimension",
    "score",
    "max_score",
    "adjudication_status",
}

ADJUDICATION_STATUSES = {"unresolved", "agreed", "adjudicated"}


def validate_review_headers(fieldnames: List[str]) -> List[str]:
    missing = [
        column for column in SUBJECTIVE_REVIEW_COLUMNS if column not in fieldnames
    ]
    return (
        [f"missing subjective review columns: {', '.join(missing)}"]
        if missing
        else []
    )


def _number(
    value: str, field: str, row_number: int, errors: List[str]
) -> Any:
    try:
        return float(value)
    except (TypeError, ValueError):
        errors.append(f"row {row_number}: {field} must be a number")
        return None


def _display_number(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def parse_review_rows(
    rows: List[Dict[str, str]], rubric_records: List[Dict[str, Any]]
) -> Tuple[List[Dict[str, Any]], List[str]]:
    normalized: List[Dict[str, Any]] = []
    errors: List[str] = []
    rubric_by_id = {record.get("id"): record for record in rubric_records}
    seen_review_ids = set()
    seen_rater_reviews = set()

    for row_number, source in enumerate(rows, start=2):
        row_errors: List[str] = []
        for field in REQUIRED_REVIEW_VALUES:
            if not str(source.get(field, "")).strip():
                row_errors.append(f"row {row_number}: {field} must not be empty")

        review_id = source.get("review_id", "")
        if review_id in seen_review_ids:
            row_errors.append(
                f"row {row_number}: duplicate review_id: {review_id}"
            )
        seen_review_ids.add(review_id)

        if source.get("scoring_basis") != "training_rubric":
            row_errors.append(
                f"row {row_number}: scoring_basis must be training_rubric"
            )

        status = source.get("adjudication_status", "")
        if status not in ADJUDICATION_STATUSES:
            row_errors.append(
                f"row {row_number}: invalid adjudication_status: {status}"
            )

        rubric_id = source.get("rubric_id", "")
        rubric = rubric_by_id.get(rubric_id)
        dimension_record = None
        if rubric is None:
            row_errors.append(f"row {row_number}: unknown rubric_id: {rubric_id}")
        else:
            expected_module = rubric.get("module_id")
            if source.get("module") != expected_module:
                row_errors.append(
                    f"row {row_number}: module must match rubric module "
                    f"{expected_module}"
                )
            expected_version = rubric.get("version")
            if source.get("rubric_version") != expected_version:
                row_errors.append(
                    f"row {row_number}: rubric_version must be {expected_version}"
                )
            if rubric.get("official") is not False:
                row_errors.append(
                    f"row {row_number}: rubric must be a non-official training rubric"
                )
            dimension_by_id = {
                dimension.get("id"): dimension
                for dimension in rubric.get("dimensions", [])
            }
            dimension_id = source.get("dimension", "")
            dimension_record = dimension_by_id.get(dimension_id)
            if dimension_record is None:
                row_errors.append(
                    f"row {row_number}: unknown rubric dimension: {dimension_id}"
                )

        score = _number(source.get("score", ""), "score", row_number, row_errors)
        maximum = _number(
            source.get("max_score", ""), "max_score", row_number, row_errors
        )
        if dimension_record is not None:
            lower = float(dimension_record.get("min_score"))
            expected_maximum = float(dimension_record.get("max_score"))
            if maximum is not None and maximum != expected_maximum:
                row_errors.append(
                    f"row {row_number}: max_score must match rubric maximum "
                    f"{_display_number(expected_maximum)}"
                )
            if score is not None and not lower <= score <= expected_maximum:
                row_errors.append(
                    f"row {row_number}: score must be between "
                    f"{_display_number(lower)} and {_display_number(expected_maximum)}"
                )

        duplicate_key = (
            source.get("attempt_id", ""),
            rubric_id,
            source.get("rubric_version", ""),
            source.get("dimension", ""),
            source.get("rater_id", ""),
        )
        if duplicate_key in seen_rater_reviews:
            row_errors.append(
                f"row {row_number}: duplicate rater review for "
                f"{duplicate_key[0]}/{duplicate_key[3]}/{duplicate_key[4]}"
            )
        seen_rater_reviews.add(duplicate_key)

        if row_errors:
            errors.extend(dict.fromkeys(row_errors))
            continue

        normalized.append(
            {
                **source,
                "score": score,
                "max_score": maximum,
            }
        )

    grouped = defaultdict(list)
    for row in normalized:
        key = (
            row["attempt_id"],
            row["rubric_id"],
            row["rubric_version"],
            row["dimension"],
        )
        grouped[key].append(row)

    for key, group in sorted(grouped.items()):
        statuses = {row["adjudication_status"] for row in group}
        label = f"{key[0]}/{key[3]}"
        if len(statuses) != 1:
            errors.append(
                f"{label}: adjudication_status must agree across raters"
            )
            continue
        status = next(iter(statuses))
        if status in {"agreed", "adjudicated"} and len(group) < 2:
            errors.append(
                f"{label}: {status} status requires at least two raters"
            )
        if status == "agreed" and len({row["score"] for row in group}) != 1:
            errors.append(f"{label}: agreed status requires equal rater scores")

    return normalized, errors


def summarize_reviews(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    grouped = defaultdict(list)
    for row in rows:
        key = (
            row["module"],
            row["rubric_id"],
            row["rubric_version"],
            row["dimension"],
        )
        grouped[key].append(row)

    dimension_averages = []
    for key, group in sorted(grouped.items()):
        dimension_averages.append(
            {
                "module": key[0],
                "rubric_id": key[1],
                "rubric_version": key[2],
                "dimension": key[3],
                "average_score": sum(row["score"] for row in group) / len(group),
                "max_score": group[0]["max_score"],
                "ratings": len(group),
            }
        )

    sample_groups = defaultdict(list)
    for row in rows:
        key = (
            row["attempt_id"],
            row["rubric_id"],
            row["rubric_version"],
            row["dimension"],
        )
        sample_groups[key].append(row)

    disagreements = []
    unresolved = set()
    for key, group in sorted(sample_groups.items()):
        scores = {row["rater_id"]: row["score"] for row in group}
        status = group[0]["adjudication_status"]
        if len(group) < 2 or status == "unresolved":
            unresolved.add(key[0])
        if len(set(scores.values())) > 1:
            disagreements.append(
                {
                    "attempt_id": key[0],
                    "module": group[0]["module"],
                    "rubric_id": key[1],
                    "rubric_version": key[2],
                    "dimension": key[3],
                    "scores": dict(sorted(scores.items())),
                    "range": max(scores.values()) - min(scores.values()),
                    "adjudication_status": status,
                }
            )

    return {
        "reviews": len(rows),
        "attempts": len({row["attempt_id"] for row in rows}),
        "dimension_averages": dimension_averages,
        "rater_disagreement": disagreements,
        "unresolved_samples": sorted(unresolved),
        "official_score_conversion": None,
        "status": "training_only",
    }
