import json
from pathlib import Path
from typing import Any, Dict, List, Optional

SOURCE_FIELDS = {
    "id", "title", "publisher", "url", "published_at", "accessed_at",
    "source_tier", "exam_years", "paper_status", "answer_status",
    "scoring_status", "license_status", "redistribution", "verification", "notes"
}
SOURCE_TIERS = {"A1", "A2", "B", "C", "D", "E"}
BANNED_RULE_WORDING = {"一定", "永远", "必选", "绝不", "三长一短", "选最长"}
RULE_STATUSES = {"DRAFT", "PROVISIONAL", "VALIDATED-SH", "PERSONALIZED", "DEPRECATED"}
MODULE_STATUSES = {"PROVISIONAL", "VALIDATED-SH", "DEPRECATED"}
COMPLETION_STATUSES = {"PLANNED", "AVAILABLE"}
TASK_PROFILE_ERAS = {"PRE_2025", "2025_PLUS"}
TASK_PROFILE_STATUSES = {"PROVISIONAL", "INCOMPATIBLE_HISTORICAL"}
TASK_FIELD_STATUSES = {"UNKNOWN", "CONFIRMED", "NOT_APPLICABLE"}
RULE_ERROR_STAGE_IDS = {
    "reading": {
        "PROMPT", "LOCATE", "PARSE", "INTEGRATE", "INFER", "COMPARE",
        "EXECUTE", "TIME",
    },
    "language-use": {
        "SLOT", "SKELETON", "PREDICATE", "NONFINITE", "CLAUSE",
        "NOMINAL", "LEXIS", "COHESION",
    },
    "cloze": {
        "SYNTAX", "COLLOCATION", "REFERENCE", "LOGIC", "EVENT_CHAIN",
        "SEMANTIC_FIELD", "STANCE", "GLOBAL_COHERENCE",
    },
    "summary": {
        "PURPOSE", "PROPOSITION", "RELATION", "SELECTION", "COMPRESSION",
        "PARAPHRASE", "FIDELITY", "LENGTH",
    },
    "translation": {
        "MEANING", "CHUNK", "PREDICATE", "RELATION", "STRUCTURE",
        "COLLOCATION", "REGISTER", "BACKCHECK",
    },
    "writing": {
        "TASK", "READER", "PURPOSE", "CONTENT", "ORGANIZATION",
        "COHESION", "LANGUAGE", "REGISTER", "REVISION",
    },
    "listening-speaking": {
        "PREVIEW", "GIST", "DETAIL", "RELATION", "NOTE", "MEMORY",
        "PRONUNCIATION", "CONTENT", "FLUENCY", "REPAIR", "DEVICE",
    },
    "full-paper": {
        "VERSION", "BASELINE", "BUDGET", "ORDER", "STOPLOSS",
        "COMPLETION", "CHECK", "RECOVERY", "SECOND_ATTEMPT",
    },
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_exam_record(record: Dict[str, Any], source_ids: set) -> List[str]:
    errors: List[str] = []
    year = record.get("exam_year", "<missing-year>")
    for source_id in record.get("source_ids", []):
        if source_id not in source_ids:
            errors.append(f"exam {year}: unknown source id: {source_id}")
    if record.get("status") == "CONFIRMED" and record.get("requires_2027_confirmation"):
        errors.append(f"exam {year}: confirmed status cannot retain unconfirmed fields")
    if record.get("baseline_year") >= record.get("exam_year", 0):
        errors.append(f"exam {year}: baseline year must precede target year")
    if record.get("score_selection") is not None and "score_selection" not in record.get(
        "requires_2027_confirmation", []
    ):
        errors.append(
            f"exam {year}: score_selection requires target-year confirmation"
        )
    return errors


def validate_rule_records(
    records: List[Dict[str, Any]],
    source_ids: set,
    expected_module_id: str = "",
    expected_prefix: str = "",
    seen_rule_ids: set = None,
    source_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
) -> List[str]:
    errors: List[str] = []
    seen = seen_rule_ids if seen_rule_ids is not None else set()
    for record in records:
        rule_id = record.get("id", "<missing-id>")
        if rule_id in seen:
            errors.append(f"duplicate rule id: {rule_id}")
        seen.add(rule_id)
        if expected_module_id and record.get("module_id") != expected_module_id:
            errors.append(
                f"{rule_id}: module_id must be {expected_module_id}"
            )
        if expected_prefix and not rule_id.startswith(expected_prefix):
            errors.append(f"{rule_id}: rule id must start with {expected_prefix}")
        if record.get("status") not in RULE_STATUSES:
            errors.append(f"{rule_id}: invalid status")
        if record.get("status") == "VALIDATED-SH" and not record.get("validation_ids"):
            errors.append(f"{rule_id}: VALIDATED-SH requires validation_ids")
        for term in BANNED_RULE_WORDING:
            if term in record.get("student_action", ""):
                errors.append(
                    f"{rule_id}: student_action contains banned absolute wording: {term}"
                )
        for source_id in record.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{rule_id}: unknown source id: {source_id}")
        error_stage_ids = record.get("error_stage_ids")
        if not isinstance(error_stage_ids, list) or not error_stage_ids or any(
            not isinstance(stage_id, str) or not stage_id.strip()
            for stage_id in (error_stage_ids or [])
        ):
            errors.append(f"{rule_id}: error_stage_ids must not be empty")
        elif len(error_stage_ids) != len(set(error_stage_ids)):
            errors.append(f"{rule_id}: duplicate error_stage_ids")
        module_id = expected_module_id or record.get("module_id", "")
        allowed_stage_ids = RULE_ERROR_STAGE_IDS.get(module_id)
        if allowed_stage_ids is None:
            errors.append(f"{rule_id}: module_id must name a known module")
        if isinstance(error_stage_ids, list) and allowed_stage_ids is not None:
            unknown_stage_ids = set(error_stage_ids) - allowed_stage_ids
            if unknown_stage_ids:
                errors.append(
                    f"{rule_id}: unknown {module_id} error_stage_ids: "
                    f"{', '.join(sorted(unknown_stage_ids))}"
                )

        basis = record.get("evidence_basis")
        official_basis = []
        research_basis = []
        if not isinstance(basis, dict):
            errors.append(f"{rule_id}: evidence_basis must be an object")
        else:
            for field in ("official", "research"):
                values = basis.get(field)
                if not isinstance(values, list) or any(
                    not isinstance(source_id, str) or not source_id.strip()
                    for source_id in (values or [])
                ):
                    errors.append(
                        f"{rule_id}: evidence_basis.{field} must be a string list"
                    )
                    values = []
                if len(values) != len(set(values)):
                    errors.append(
                        f"{rule_id}: duplicate evidence_basis.{field} source"
                    )
                if field == "official":
                    official_basis = values
                else:
                    research_basis = values
            hypothesis = basis.get("project_hypothesis")
            if not isinstance(hypothesis, str) or not hypothesis.strip():
                errors.append(
                    f"{rule_id}: evidence_basis.project_hypothesis must not be empty"
                )

            overlap = set(official_basis) & set(research_basis)
            if overlap:
                errors.append(
                    f"{rule_id}: evidence source cannot be both official and "
                    f"research: {', '.join(sorted(overlap))}"
                )
            record_sources = set(record.get("source_ids", []))
            classified_sources = set(official_basis) | set(research_basis)
            missing_from_basis = record_sources - classified_sources
            if missing_from_basis:
                errors.append(
                    f"{rule_id}: source_ids missing from evidence_basis: "
                    f"{', '.join(sorted(missing_from_basis))}"
                )
            undeclared_sources = classified_sources - record_sources
            if undeclared_sources:
                errors.append(
                    f"{rule_id}: evidence_basis sources missing from source_ids: "
                    f"{', '.join(sorted(undeclared_sources))}"
                )
            invalid_official = [
                source_id for source_id in official_basis
                if source_id.startswith("RESEARCH-")
            ]
            if invalid_official:
                errors.append(
                    f"{rule_id}: official evidence cannot use RESEARCH source: "
                    f"{', '.join(sorted(invalid_official))}"
                )
            invalid_research = [
                source_id for source_id in research_basis
                if not source_id.startswith("RESEARCH-")
            ]
            if invalid_research:
                errors.append(
                    f"{rule_id}: research evidence must use RESEARCH source: "
                    f"{', '.join(sorted(invalid_research))}"
                )

        labels = record.get("evidence_labels", [])
        if "HYPOTHESIS" in labels and {
            "OFFICIAL-NORM", "OFFICIAL-OBSERVED"
        } & set(labels):
            errors.append(
                f"{rule_id}: whole-rule HYPOTHESIS cannot also be "
                "OFFICIAL-NORM or OFFICIAL-OBSERVED"
            )
        if "RESEARCH-SUPPORTED" in labels:
            has_research = source_by_id is not None and any(
                source_by_id.get(source_id, {}).get("source_tier") == "D"
                and source_by_id.get(source_id, {}).get("paper_status")
                == "research_only"
                for source_id in research_basis
            )
            if not has_research:
                errors.append(
                    f"{rule_id}: RESEARCH-SUPPORTED requires D research evidence"
                )
        if "OFFICIAL-NORM" in labels:
            has_norm = source_by_id is not None and any(
                source_by_id.get(source_id, {}).get("source_tier") == "A1"
                for source_id in official_basis
            )
            if not has_norm:
                errors.append(
                    f"{rule_id}: OFFICIAL-NORM requires A1 official evidence"
                )
        if "OFFICIAL-OBSERVED" in labels:
            has_observation = source_by_id is not None and any(
                source_by_id.get(source_id, {}).get("source_tier") == "A2"
                for source_id in official_basis
            )
            if not has_observation:
                errors.append(
                    f"{rule_id}: OFFICIAL-OBSERVED requires A2 official evidence"
                )
        for field in ("applies_when", "not_when", "failure_modes"):
            if not record.get(field):
                errors.append(f"{rule_id}: {field} must not be empty")
        if not record.get("fallback"):
            errors.append(f"{rule_id}: fallback must not be empty")
    return errors


def validate_module_records(
    records: List[Dict[str, Any]], source_ids: set, root: Path
) -> List[str]:
    errors: List[str] = []
    seen = set()
    for record in records:
        module_id = record.get("id", "<missing-id>")
        if module_id in seen:
            errors.append(f"duplicate module id: {module_id}")
        seen.add(module_id)
        if record.get("status") not in MODULE_STATUSES:
            errors.append(f"module {module_id}: invalid status")
        if record.get("completion_status") not in COMPLETION_STATUSES:
            errors.append(f"module {module_id}: invalid completion_status")
        for source_id in record.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"module {module_id}: unknown source id: {source_id}")
        if not record.get("limitations"):
            errors.append(f"module {module_id}: limitations must not be empty")
        if not record.get("fallback"):
            errors.append(f"module {module_id}: fallback must not be empty")
        if record.get("completion_status") != "AVAILABLE":
            continue
        rule_file = record.get("rule_file", "")
        if not rule_file or not (root / rule_file).is_file():
            errors.append(f"module {module_id}: missing rule file: {rule_file}")
        for handbook_file in record.get("handbook_files", []):
            path = root / handbook_file
            if not path.is_file():
                errors.append(
                    f"module {module_id}: missing handbook file: {handbook_file}"
                )
            elif "quick-card" in path.name and len(
                path.read_text(encoding="utf-8").splitlines()
            ) > 120:
                errors.append(f"module {module_id}: quick card exceeds 120 lines")
    return errors


def validate_rubric_records(
    records: List[Dict[str, Any]],
    source_ids: set,
    module_ids: set,
    official_scoring_source_ids: set = None,
) -> List[str]:
    errors: List[str] = []
    seen = set()
    official_sources = official_scoring_source_ids or set()
    for record in records:
        rubric_id = record.get("id", "<missing-id>")
        if rubric_id in seen:
            errors.append(f"duplicate rubric id: {rubric_id}")
        seen.add(rubric_id)
        module_id = record.get("module_id")
        if module_id not in module_ids:
            errors.append(f"{rubric_id}: unknown module id: {module_id}")
        record_sources = set(record.get("source_ids", []))
        for source_id in record_sources:
            if source_id not in source_ids:
                errors.append(f"{rubric_id}: unknown source id: {source_id}")
        if record.get("official") is True and not (
            record_sources & official_sources
        ):
            errors.append(
                f"{rubric_id}: official rubric requires an official scoring source"
            )
        if record.get("official") is False and record.get(
            "official_score_conversion"
        ) is not None:
            errors.append(
                f"{rubric_id}: training rubric cannot define official score conversion"
            )
        disclaimer = str(record.get("disclaimer", ""))
        if "非官方" not in disclaimer and "not official" not in disclaimer.lower():
            errors.append(
                f"{rubric_id}: disclaimer must identify non-official status"
            )
        dimensions = record.get("dimensions")
        if not isinstance(dimensions, list) or not dimensions:
            errors.append(f"{rubric_id}: dimensions must not be empty")
            continue
        dimension_ids = set()
        for dimension in dimensions:
            dimension_id = dimension.get("id", "<missing-id>")
            if dimension_id in dimension_ids:
                errors.append(
                    f"{rubric_id}: duplicate dimension id: {dimension_id}"
                )
            dimension_ids.add(dimension_id)
            lower = dimension.get("min_score")
            upper = dimension.get("max_score")
            numeric = (
                isinstance(lower, (int, float))
                and not isinstance(lower, bool)
                and isinstance(upper, (int, float))
                and not isinstance(upper, bool)
            )
            if not numeric or lower < 0 or upper <= lower:
                errors.append(f"{rubric_id}/{dimension_id}: invalid score bounds")
            if not dimension.get("descriptors"):
                errors.append(
                    f"{rubric_id}/{dimension_id}: descriptors must not be empty"
                )
        protocol = record.get("review_protocol", {})
        if protocol.get("double_rating_recommended") is not True:
            errors.append(f"{rubric_id}: double rating guidance is required")
        if protocol.get("retain_disagreement") is not True:
            errors.append(f"{rubric_id}: disagreement retention is required")
        if protocol.get("ai_role") != "second_opinion_only":
            errors.append(f"{rubric_id}: AI role must be second_opinion_only")
    return errors


def validate_task_profiles(
    records: List[Dict[str, Any]], source_ids: set
) -> List[str]:
    errors: List[str] = []
    seen_ids = set()
    structure_eras: Dict[str, set] = {}
    for record in records:
        profile_id = record.get("id", "<missing-id>")
        if profile_id in seen_ids:
            errors.append(f"duplicate task profile id: {profile_id}")
        seen_ids.add(profile_id)

        era = record.get("era")
        if era not in TASK_PROFILE_ERAS:
            errors.append(f"{profile_id}: invalid era")
        structure_id = record.get("structure_id")
        if not structure_id:
            errors.append(f"{profile_id}: structure_id must not be empty")
        else:
            structure_eras.setdefault(structure_id, set()).add(era)
        if record.get("status") not in TASK_PROFILE_STATUSES:
            errors.append(f"{profile_id}: invalid status")
        if not record.get("version"):
            errors.append(f"{profile_id}: version must not be empty")
        for source_id in record.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{profile_id}: unknown source id: {source_id}")
        if not record.get("stable_ability_ids"):
            errors.append(f"{profile_id}: stable_ability_ids must not be empty")
        if not record.get("limitations"):
            errors.append(f"{profile_id}: limitations must not be empty")
        if not record.get("activation_gate"):
            errors.append(f"{profile_id}: activation_gate must not be empty")

        material_access = record.get("material_access")
        if material_access in {"gated_link_only", "closed_link_only"} and record.get(
            "redistribution"
        ) != "link_only":
            errors.append(
                f"{profile_id}: gated material access requires link_only"
            )
        if record.get("simulation_score_interpretation") == "formal_score":
            errors.append(
                f"{profile_id}: simulation score cannot be formal_score"
            )

        task_fields = record.get("task_fields")
        if not isinstance(task_fields, dict) or not task_fields:
            errors.append(f"{profile_id}: task_fields must not be empty")
            continue
        for field_id, field in task_fields.items():
            status = field.get("status")
            label = f"{profile_id}/{field_id}"
            if status not in TASK_FIELD_STATUSES:
                errors.append(f"{label}: invalid task field status")
                continue
            field_sources = field.get("source_ids", [])
            for source_id in field_sources:
                if source_id not in source_ids:
                    errors.append(f"{label}: unknown source id: {source_id}")
            if status == "UNKNOWN":
                if field.get("value") is not None:
                    errors.append(f"{label}: UNKNOWN field must have null value")
                if field_sources:
                    errors.append(f"{label}: UNKNOWN field must not cite source_ids")
            elif status == "CONFIRMED":
                if field.get("value") is None:
                    errors.append(f"{label}: CONFIRMED field requires a value")
                if not field_sources:
                    errors.append(f"{label}: CONFIRMED field requires source_ids")
            elif field.get("value") is not None:
                errors.append(f"{label}: NOT_APPLICABLE field must have null value")

    for structure_id, eras in structure_eras.items():
        if {"PRE_2025", "2025_PLUS"}.issubset(eras):
            errors.append(
                f"structure id {structure_id} cannot span PRE_2025 and 2025_PLUS"
            )
    return errors


def validate_case_records(
    cases: List[Dict[str, Any]],
    source_by_id: Dict[str, Dict[str, Any]],
    rule_ids: set,
) -> List[str]:
    errors: List[str] = []
    for case in cases:
        case_id = case.get("id", "<missing-id>")
        source_id = case.get("source_id")
        source = source_by_id.get(source_id)
        if source is None:
            errors.append(f"{case_id}: unknown source id: {source_id}")
            continue
        if case.get("adjudication_status") == "ANALYSED" and not case.get(
            "question_demands"
        ):
            errors.append(f"{case_id}: ANALYSED requires a non-empty question_demands")
        if case.get("answer_status") == "official_page" and source.get(
            "source_tier"
        ) not in {"A1", "A2", "B"}:
            errors.append(
                f"{case_id}: official answer status requires A1, A2, or B source evidence"
            )
        for rule_id in case.get("rule_ids", []):
            if rule_id not in rule_ids:
                errors.append(f"{case_id}: unknown rule id: {rule_id}")
    return errors


def validate_repository(root: Path) -> List[str]:
    path = root / "data/sources/sources.json"
    if not path.exists():
        return ["missing data/sources/sources.json"]
    records = load_json(path)
    errors: List[str] = []
    seen = set()
    source_by_id: Dict[str, Dict[str, Any]] = {}
    for record in records:
        source_id = record.get("id", "<missing-id>")
        missing = sorted(SOURCE_FIELDS - set(record))
        if missing:
            errors.append(f"{source_id}: missing fields: {', '.join(missing)}")
        if source_id in seen:
            errors.append(f"duplicate source id: {source_id}")
        seen.add(source_id)
        source_by_id[source_id] = record
        if record.get("source_tier") not in SOURCE_TIERS:
            errors.append(f"{source_id}: invalid source_tier")
        is_research = source_id.startswith("RESEARCH-") or record.get(
            "paper_status"
        ) == "research_only"
        if is_research:
            if record.get("source_tier") != "D":
                errors.append(f"{source_id}: research source_tier must be D")
            if record.get("paper_status") != "research_only":
                errors.append(f"{source_id}: research paper_status must be research_only")
            if not isinstance(record.get("venue"), str) or not record.get(
                "venue", ""
            ).strip():
                errors.append(f"{source_id}: research venue must not be empty")
        if record.get("license_status") == "unknown" and record.get("redistribution") != "link_only":
            errors.append(f"{source_id}: unknown license requires link_only")
    exam_path = root / "data/exams/2027.json"
    if exam_path.exists():
        errors.extend(validate_exam_record(load_json(exam_path), seen))
    task_profile_path = root / "data/task-profiles/listening-speaking.json"
    if task_profile_path.exists():
        errors.extend(validate_task_profiles(load_json(task_profile_path), seen))
    rule_ids = set()
    module_path = root / "data/modules/modules.json"
    if module_path.exists():
        modules = load_json(module_path)
        errors.extend(validate_module_records(modules, seen, root))
        for module in modules:
            rule_path = root / module.get("rule_file", "")
            if not rule_path.is_file():
                continue
            rules = load_json(rule_path)
            errors.extend(
                validate_rule_records(
                    rules,
                    seen,
                    expected_module_id=module.get("id", ""),
                    expected_prefix=module.get("rule_prefix", ""),
                    seen_rule_ids=rule_ids,
                    source_by_id=source_by_id,
                )
            )
        rubric_path = root / "data/rubrics/rubrics.json"
        if rubric_path.is_file():
            official_scoring_source_ids = {
                source_id
                for source_id, source in source_by_id.items()
                if source.get("scoring_status")
                in {"official", "official_rubric", "official_scoring"}
            }
            errors.extend(
                validate_rubric_records(
                    load_json(rubric_path),
                    seen,
                    {module.get("id") for module in modules},
                    official_scoring_source_ids,
                )
            )
    else:
        rule_path = root / "data/rules/reading.json"
        if rule_path.exists():
            rules = load_json(rule_path)
            errors.extend(
                validate_rule_records(rules, seen, source_by_id=source_by_id)
            )
            rule_ids = {rule.get("id") for rule in rules}
    case_path = root / "data/cases/reading.json"
    if case_path.exists():
        errors.extend(validate_case_records(load_json(case_path), source_by_id, rule_ids))
    return errors
