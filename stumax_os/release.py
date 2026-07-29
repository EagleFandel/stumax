import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlsplit

from stumax_os.validation import BANNED_RULE_WORDING


EXPECTED_RELEASE_VERSION = "2027.1.0-PROVISIONAL"
REQUIRED_MODULE_IDS = (
    "language-use",
    "cloze",
    "reading",
    "summary",
    "translation",
    "writing",
    "listening-speaking",
    "full-paper",
)
RELEASE_MODULE_STATUSES = {"PROVISIONAL", "VALIDATED-SH"}
RELEASE_RULE_STATUSES = {"PROVISIONAL", "VALIDATED-SH", "PERSONALIZED"}
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
REQUIRED_RELEASE_CONTRACT_CLAUSES = {
    "known_external_blockers": (
        "2027 official administration, timing, opportunities, task structure, and scoring details remain unconfirmed",
        "No legally usable frozen Shanghai formal-exam validation corpus with authoritative keys is registered",
        "Official 2027 subjective-task rubrics are unavailable; project rubrics remain training-only",
        "Official listening-speaking simulations are gated and remain link-only",
    ),
    "evidence_contracts": (
        "Each public rule declares its ID, status, sources, applicability boundary, fallback, failure modes, evidence basis, counterexample search, and validation IDs.",
        "All public rules remain PROVISIONAL until their Shanghai-specific validation evidence is registered.",
        "Research sources use tier D and canonical publisher/venue metadata; official background sources do not upgrade whole operational rules beyond HYPOTHESIS.",
        "Public materials remain link-only unless redistribution permission is confirmed; private materials remain Git-ignored.",
        "Attempt metrics separate validation-eligible official or human-adjudicated answers from third-party practice and exclude unknown keys from score denominators.",
    ),
    "rejected_heuristics": (
        "Answer length, answer-position distribution, original-word recurrence, first-and-last-sentence-only main-idea, and absolute-word elimination are not answer rules.",
        "Question-first is a personal A/B choice, not a universal default.",
        "Comma or suffix algorithms, Chinese word-for-word translation, fixed-collocation-only selection, local-window-only cloze, polarity-only cloze, high-frequency-word guessing, whole-essay templates, and official-score conversion from training rubrics are rejected.",
    ),
    "validated_sh_requirements": (
        "Verify legal access, source identity, and authoritative answers for every Shanghai formal-exam item used.",
        "Split complete passages or papers into development, tuning, and frozen validation sets.",
        "Pre-register minimum sample size, effect threshold, harm threshold, and withdrawal conditions before viewing frozen results.",
        "Complete independent double annotation, record disagreements, and obtain final human adjudication; AI cannot override official answers or adjudications.",
        "Demonstrate transfer on delayed unseen materials; repeated seen items do not count as transfer.",
        "Register a frozen validation ID, counterexample record, applicability boundary, and fallback for every rule proposed for upgrade.",
        "Re-run content validation and the full test suite with no overall or task-level harm above the pre-registered threshold.",
    ),
}


def _read_json(path: Path, label: str, errors: List[str]) -> Any:
    if not path.is_file():
        errors.append(f"release: missing {label}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        errors.append(f"release: invalid {label}: {error}")
        return None


def _safe_path(
    root: Path, value: Any, label: str, errors: List[str]
) -> Optional[Tuple[Path, str]]:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"release: invalid path: {label}")
        return None
    relative = Path(value)
    if relative.is_absolute():
        errors.append(f"release: path escapes root: {value}")
        return None
    resolved = (root / relative).resolve()
    try:
        normalized = resolved.relative_to(root).as_posix()
    except ValueError:
        errors.append(f"release: path escapes root: {value}")
        return None
    return resolved, normalized


def _validate_string_list(
    record: Dict[str, Any], field: str, errors: List[str]
) -> List[str]:
    value = record.get(field)
    if not isinstance(value, list) or not value or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        errors.append(f"release: invalid {field}")
        return []
    return value


def _validate_release_contracts(
    release: Dict[str, Any], errors: List[str]
) -> None:
    for field, required_clauses in REQUIRED_RELEASE_CONTRACT_CLAUSES.items():
        clauses = _validate_string_list(release, field, errors)
        for clause in required_clauses:
            if clause not in clauses:
                errors.append(
                    f"release: missing required {field} clause: {clause}"
                )


def _local_link_targets(
    markdown_path: Path, root: Path, errors: List[str]
) -> Set[str]:
    try:
        text = markdown_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        errors.append(
            f"release: invalid handbook file: "
            f"{markdown_path.relative_to(root).as_posix()}: {error}"
        )
        return set()
    targets: Set[str] = set()
    for raw_destination in MARKDOWN_LINK_RE.findall(text):
        destination = raw_destination.strip().strip("<>")
        if not destination or destination.startswith("#"):
            continue
        parsed = urlsplit(destination)
        if parsed.scheme or destination.startswith("mailto:"):
            continue
        path_part = destination.split("#", 1)[0]
        safe = _safe_path(
            root,
            str(markdown_path.parent.relative_to(root) / path_part),
            destination,
            errors,
        )
        if safe is None:
            continue
        target, normalized = safe
        if not target.is_file():
            errors.append(
                f"release: broken handbook link: "
                f"{markdown_path.relative_to(root).as_posix()} -> {destination}"
            )
            continue
        targets.add(normalized)
    return targets


def _audit_private_materials(root: Path, errors: List[str]) -> None:
    directory = root / "private/materials"
    if not directory.is_dir():
        return
    files = [
        path for path in directory.rglob("*")
        if path.is_file() and path.name != ".gitkeep"
    ]
    if not files:
        return
    try:
        inside_git = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        inside_git = None
    if inside_git is None or inside_git.returncode != 0:
        for path in files:
            relative = path.relative_to(root).as_posix()
            errors.append(
                f"release: cannot verify private material protection: {relative}"
            )
        return
    for path in files:
        relative = path.relative_to(root).as_posix()
        tracked = subprocess.run(
            ["git", "ls-files", "--error-unmatch", "--", relative],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        ).returncode == 0
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", "--", relative],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        ).returncode == 0
        if tracked:
            errors.append(f"release: private material is tracked: {relative}")
        if not ignored:
            errors.append(f"release: private material is not ignored: {relative}")


def audit_release(root: Path, expected_version: str) -> List[str]:
    root = root.resolve()
    errors: List[str] = []
    release = _read_json(root / "data/release.json", "data/release.json", errors)
    if not isinstance(release, dict):
        if release is not None:
            errors.append("release: invalid data/release.json: expected object")
        return sorted(set(errors))

    found_version = release.get("version", "<missing>")
    if found_version != expected_version:
        errors.append(
            f"release: version mismatch: expected {expected_version}, "
            f"found {found_version}"
        )
    if not isinstance(found_version, str) or not found_version.endswith(
        "-PROVISIONAL"
    ):
        errors.append("release: version must end with -PROVISIONAL")
    if release.get("status") != "PROVISIONAL":
        errors.append("release: status must be PROVISIONAL")
    target_year = release.get("target_year")
    baseline_year = release.get("baseline_year")
    if type(target_year) is not int or target_year != 2027:
        errors.append("release: target_year must be 2027")
    if type(baseline_year) is not int or baseline_year != 2026:
        errors.append("release: baseline_year must be 2026")
    if type(target_year) is int and type(baseline_year) is int and (
        baseline_year >= target_year
    ):
        errors.append("release: baseline_year must precede target_year")

    manifest_modules = _validate_string_list(
        release, "required_module_ids", errors
    )
    if len(manifest_modules) != len(set(manifest_modules)):
        errors.append("release: duplicate required_module_ids")
    if set(manifest_modules) != set(REQUIRED_MODULE_IDS):
        errors.append("release: required_module_ids must name exactly eight modules")
    _validate_string_list(release, "required_commands", errors)
    _validate_release_contracts(release, errors)

    modules_value = _read_json(
        root / "data/modules/modules.json", "data/modules/modules.json", errors
    )
    if not isinstance(modules_value, list):
        if modules_value is not None:
            errors.append("release: invalid data/modules/modules.json: expected list")
        _audit_private_materials(root, errors)
        return sorted(set(errors))

    modules: Dict[str, Dict[str, Any]] = {}
    duplicate_modules: Set[str] = set()
    for module in modules_value:
        if not isinstance(module, dict):
            errors.append("release: invalid module record")
            continue
        module_id = module.get("id", "<missing-id>")
        if module_id in modules:
            duplicate_modules.add(str(module_id))
        modules[str(module_id)] = module
    for module_id in sorted(duplicate_modules):
        errors.append(f"release: duplicate module id: {module_id}")

    module_handbooks: Dict[str, List[Tuple[Path, str]]] = {}
    module_rule_ids: Dict[str, Set[str]] = {}
    module_prefixes: Dict[str, str] = {}
    for module_id in REQUIRED_MODULE_IDS:
        module = modules.get(module_id)
        if module is None:
            errors.append(f"release: missing required module: {module_id}")
            continue
        if module.get("completion_status") != "AVAILABLE":
            errors.append(
                f"release: required module is not AVAILABLE: {module_id}"
            )
        if module.get("status") not in RELEASE_MODULE_STATUSES:
            errors.append(f"release: invalid module status: {module_id}")
        if module.get("target_exam_year") != target_year:
            errors.append(f"release: module target year mismatch: {module_id}")
        if module.get("baseline_year") != baseline_year:
            errors.append(f"release: module baseline year mismatch: {module_id}")

        rule_prefix = module.get("rule_prefix")
        if not isinstance(rule_prefix, str) or not rule_prefix:
            errors.append(f"release: invalid rule prefix: {module_id}")
            rule_prefix = ""
        module_prefixes[module_id] = rule_prefix
        safe_rule = _safe_path(
            root, module.get("rule_file"), f"{module_id} rule_file", errors
        )
        rule_ids: Set[str] = set()
        if safe_rule is not None:
            rule_path, normalized_rule_path = safe_rule
            rules = _read_json(rule_path, normalized_rule_path, errors)
            if not isinstance(rules, list):
                if rules is not None:
                    errors.append(
                        f"release: invalid rule file: {normalized_rule_path}"
                    )
            else:
                for rule in rules:
                    if not isinstance(rule, dict):
                        errors.append(
                            f"release: invalid rule record: {normalized_rule_path}"
                        )
                        continue
                    rule_id = str(rule.get("id", "<missing-id>"))
                    rule_ids.add(rule_id)
                    if rule.get("module_id") != module_id:
                        errors.append(
                            f"release: rule module mismatch: {rule_id}: {module_id}"
                        )
                    if rule.get("status") not in RELEASE_RULE_STATUSES:
                        errors.append(
                            f"release: unpublished rule status: {rule_id}: "
                            f"{rule.get('status')}"
                        )
                    if rule.get("status") == "VALIDATED-SH" and not rule.get(
                        "validation_ids"
                    ):
                        errors.append(
                            f"release: VALIDATED-SH rule lacks validation_ids: "
                            f"{rule_id}"
                        )
                    action = str(rule.get("student_action", ""))
                    for term in BANNED_RULE_WORDING:
                        if term in action:
                            errors.append(
                                "release: banned absolute wording in "
                                f"student_action: {rule_id}: {term}"
                            )
        module_rule_ids[module_id] = rule_ids

        handbook_values = module.get("handbook_files")
        if not isinstance(handbook_values, list) or len(handbook_values) != 4:
            errors.append(
                f"release: module must declare four handbook files: {module_id}"
            )
            handbook_values = []
        if len(handbook_values) != len(set(map(str, handbook_values))):
            errors.append(f"release: duplicate handbook path: {module_id}")
        handbooks: List[Tuple[Path, str]] = []
        for value in handbook_values:
            safe_handbook = _safe_path(
                root, value, f"{module_id} handbook file", errors
            )
            if safe_handbook is None:
                continue
            path, normalized = safe_handbook
            if path.suffix.lower() != ".md":
                errors.append(f"release: handbook is not Markdown: {normalized}")
            if not path.is_file():
                errors.append(f"release: missing handbook file: {normalized}")
                continue
            handbooks.append((path, normalized))
        quick_cards = [item for item in handbooks if "quick-card" in item[0].name]
        if len(quick_cards) != 1:
            errors.append(
                f"release: module must declare one quick card: {module_id}"
            )
        elif len(quick_cards[0][0].read_text(encoding="utf-8").splitlines()) > 120:
            errors.append(
                f"release: quick card exceeds 120 lines: {quick_cards[0][1]}"
            )
        module_handbooks[module_id] = handbooks

    system_map_path = root / "docs/handbook/2027/01-system-map.md"
    if not system_map_path.is_file():
        errors.append("release: missing docs/handbook/2027/01-system-map.md")
        system_map_targets: Set[str] = set()
    else:
        system_map_targets = _local_link_targets(system_map_path, root, errors)

    prefixes = [prefix.rstrip("-") for prefix in module_prefixes.values() if prefix]
    rule_token_re = None
    if prefixes:
        rule_token_re = re.compile(
            r"\b(?:" + "|".join(map(re.escape, prefixes))
            + r")-[A-Z0-9]+(?:-[A-Z0-9]+)*-[0-9]{3}\b"
        )
    for module_id, handbooks in module_handbooks.items():
        for handbook_path, normalized in handbooks:
            if normalized not in system_map_targets:
                errors.append(
                    f"release: system map missing handbook link: {normalized}"
                )
            _local_link_targets(handbook_path, root, errors)
            if rule_token_re is None:
                continue
            text = handbook_path.read_text(encoding="utf-8")
            for token in set(rule_token_re.findall(text)):
                if token not in module_rule_ids.get(module_id, set()):
                    errors.append(
                        f"release: handbook references foreign or unknown rule: "
                        f"{normalized}: {token}"
                    )

    _audit_private_materials(root, errors)
    return sorted(set(errors))
