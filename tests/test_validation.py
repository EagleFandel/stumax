import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from stumax_os.validation import (
    validate_module_records,
    validate_repository,
    validate_rubric_records,
    validate_rule_records,
    validate_task_profiles,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class RepositoryValidationTests(unittest.TestCase):
    def make_root(self, sources, exam=None, rules=None, cases=None):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        (root / "data/sources").mkdir(parents=True)
        (root / "data/sources/sources.json").write_text(
            json.dumps(sources, ensure_ascii=False), encoding="utf-8"
        )
        for relative, value in (
            ("data/exams/2027.json", exam),
            ("data/rules/reading.json", rules),
            ("data/cases/reading.json", cases),
        ):
            if value is not None:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        self.addCleanup(temp.cleanup)
        return root

    def test_missing_source_registry_is_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            errors = validate_repository(Path(directory))
        self.assertIn("missing data/sources/sources.json", errors)

    def test_duplicate_source_ids_are_rejected(self):
        record = {
            "id": "SOURCE-1", "title": "Title", "publisher": "Publisher",
            "url": "https://example.com/source", "published_at": "2026-01-01",
            "accessed_at": "2026-07-28", "source_tier": "C", "exam_years": [2026],
            "paper_status": "commentary_only", "answer_status": "none",
            "scoring_status": "none", "license_status": "unknown",
            "redistribution": "link_only", "verification": "single_unverified",
            "notes": "Test record"
        }
        errors = validate_repository(self.make_root([record, record]))
        self.assertIn("duplicate source id: SOURCE-1", errors)

    def test_unknown_license_must_be_link_only(self):
        record = {
            "id": "SOURCE-1", "title": "Title", "publisher": "Publisher",
            "url": "https://example.com/source", "published_at": "2026-01-01",
            "accessed_at": "2026-07-28", "source_tier": "C", "exam_years": [2026],
            "paper_status": "commentary_only", "answer_status": "none",
            "scoring_status": "none", "license_status": "unknown",
            "redistribution": "allowed", "verification": "single_unverified",
            "notes": "Test record"
        }
        errors = validate_repository(self.make_root([record]))
        self.assertIn("SOURCE-1: unknown license requires link_only", errors)

    def test_cli_can_be_run_as_a_script(self):
        project_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                [sys.executable, str(project_root / "scripts/validate_content.py")],
                cwd=directory,
                capture_output=True,
                text=True,
            )
        self.assertEqual(1, completed.returncode)
        self.assertIn("ERROR: missing data/sources/sources.json", completed.stdout)
        self.assertEqual("", completed.stderr)

    def test_exam_rejects_unknown_source(self):
        exam = {
            "exam_year": 2027,
            "baseline_year": 2026,
            "status": "PROVISIONAL_BASELINE",
            "source_ids": ["UNKNOWN-SOURCE"],
            "requires_2027_confirmation": ["total_score"],
        }
        errors = validate_repository(self.make_root([], exam=exam))
        self.assertIn("exam 2027: unknown source id: UNKNOWN-SOURCE", errors)

    def test_confirmed_exam_cannot_keep_unconfirmed_fields(self):
        exam = {
            "exam_year": 2027,
            "baseline_year": 2026,
            "status": "CONFIRMED",
            "source_ids": [],
            "requires_2027_confirmation": ["total_score"],
        }
        errors = validate_repository(self.make_root([], exam=exam))
        self.assertIn("exam 2027: confirmed status cannot retain unconfirmed fields", errors)

    def test_2025_listening_speaking_boundary_has_registered_source(self):
        project_root = Path(__file__).resolve().parents[1]
        sources = json.loads(
            (project_root / "data/sources/sources.json").read_text(encoding="utf-8")
        )
        source_ids = {source["id"] for source in sources}
        exam_map = (project_root / "docs/handbook/2027/00-exam-map.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("SHMEEA-SPRING-2025", source_ids)
        self.assertIn("SHMEEA-SPRING-2025", exam_map)

    def test_research_sources_use_research_tier_and_canonical_venue(self):
        sources = json.loads(
            (PROJECT_ROOT / "data/sources/sources.json").read_text(
                encoding="utf-8"
            )
        )
        research = [
            source for source in sources if source["id"].startswith("RESEARCH-")
        ]
        self.assertTrue(research)
        for source in research:
            with self.subTest(source_id=source["id"]):
                self.assertEqual("D", source["source_tier"])
                self.assertEqual("research_only", source["paper_status"])
                self.assertTrue(source.get("publisher"))
                self.assertTrue(source.get("venue"))

    def test_research_source_metadata_contract_is_enforced(self):
        source = self.valid_source("RESEARCH-TEST", "B")
        source["paper_status"] = "research_only"
        errors = validate_repository(self.make_root([source]))
        self.assertIn("RESEARCH-TEST: research source_tier must be D", errors)
        self.assertIn("RESEARCH-TEST: research venue must not be empty", errors)

    def test_simulation_notice_remains_observational_context(self):
        sources = json.loads(
            (PROJECT_ROOT / "data/sources/sources.json").read_text(
                encoding="utf-8"
            )
        )
        source = next(
            record for record in sources if record["id"] == "SHMEEA-SPEAKING-2026"
        )
        rules = json.loads(
            (PROJECT_ROOT / "data/rules/listening-speaking.json").read_text(
                encoding="utf-8"
            )
        )
        device = next(rule for rule in rules if rule["id"] == "LS-DEVICE-001")
        self.assertEqual("A2", source["source_tier"])
        self.assertNotIn("OFFICIAL-NORM", device["evidence_labels"])

    def test_student_preparation_guidance_has_scope_and_fallback_boundaries(self):
        project_root = Path(__file__).resolve().parents[1]
        exam_map = (project_root / "docs/handbook/2027/00-exam-map.md").read_text(
            encoding="utf-8"
        )
        for heading in ("适用", "不适用", "回退", "证据状态"):
            with self.subTest(heading=heading):
                self.assertIn(heading, exam_map)

    def valid_rule(self, rule_id):
        return {
            "id": rule_id,
            "module_id": "reading",
            "title": "测试规则",
            "student_action": "先核对证据，再决定答案。",
            "status": "PROVISIONAL",
            "evidence_labels": ["HYPOTHESIS"],
            "source_ids": [],
            "applies_when": ["题目要求文本理解时"],
            "not_when": ["题面来源不可核验时"],
            "fallback": "降低信心并回到题干限制条件。",
            "failure_modes": ["忽略限制条件"],
            "error_stage_ids": ["PROMPT"],
            "evidence_basis": {
                "official": [],
                "research": [],
                "project_hypothesis": "Test-only operational hypothesis.",
            },
            "known_example_ids": [],
            "counterexample_search": {
                "scope": "formal-paper metadata",
                "result": "No universal claim made.",
            },
            "validation_ids": [],
            "version": "2027.0.1",
        }

    def valid_source(self, source_id, source_tier):
        return {
            "id": source_id,
            "title": "Source",
            "publisher": "Publisher",
            "url": "https://example.com/source",
            "published_at": "2008-01-01",
            "accessed_at": "2026-07-28",
            "source_tier": source_tier,
            "exam_years": [2008],
            "paper_status": "official_full_page",
            "answer_status": "unknown",
            "scoring_status": "unknown",
            "license_status": "unknown",
            "redistribution": "link_only",
            "verification": "primary_source",
            "notes": "Test source",
        }

    def valid_case(self, case_id, source_id):
        return {
            "id": case_id,
            "exam_year": 2008,
            "session": "autumn",
            "source_id": source_id,
            "paper_status": "official_full_page",
            "answer_status": "unknown",
            "redistribution": "link_only",
            "passage_reference": "Official page image; full text is not mirrored.",
            "item_reference": "Not assigned because adjudication_status is UNANALYSED.",
            "question_demands": [],
            "evidence_note": "No analysis claimed.",
            "rule_ids": [],
            "adjudication_status": "UNANALYSED",
            "notes": "Historical intake record.",
        }

    def valid_module(self, module_id, completion_status="PLANNED"):
        return {
            "id": module_id,
            "title": module_id,
            "status": "PROVISIONAL",
            "completion_status": completion_status,
            "target_exam_year": 2027,
            "baseline_year": 2026,
            "officially_observed": False,
            "source_ids": [],
            "rule_file": f"data/rules/{module_id}.json",
            "rule_prefix": f"{module_id.upper()}-",
            "handbook_files": [
                f"docs/handbook/2027/{module_id}/{name}"
                for name in (
                    "01-map.md",
                    "02-sop-beginner.md",
                    "03-quick-card.md",
                    "04-training-loop.md",
                )
            ],
            "limitations": ["Test limitation"],
            "fallback": "Use the general evidence process.",
        }

    def valid_rubric(self, rubric_id="RUBRIC-TEST-001", module_id="summary"):
        return {
            "id": rubric_id,
            "module_id": module_id,
            "title": "Training rubric",
            "official": False,
            "source_ids": [],
            "version": "2027.0.3",
            "official_score_conversion": None,
            "disclaimer": "本量表为项目训练量表，非官方评分细则，不能换算正式分数。",
            "dimensions": [
                {
                    "id": "TASK",
                    "title": "Task",
                    "min_score": 0,
                    "max_score": 4,
                    "descriptors": {"0": "Missing", "2": "Partial", "4": "Complete"},
                }
            ],
            "review_protocol": {
                "double_rating_recommended": True,
                "retain_disagreement": True,
                "ai_role": "second_opinion_only",
            },
        }

    def valid_task_profile(self, profile_id="PROFILE-POST", era="2025_PLUS"):
        return {
            "id": profile_id,
            "era": era,
            "structure_id": f"STRUCTURE-{profile_id}",
            "version": "2027.1.0",
            "status": "PROVISIONAL",
            "source_ids": ["SOURCE-1"],
            "stable_ability_ids": ["GIST", "DETAIL", "INTELLIGIBILITY"],
            "task_fields": {
                "task_types": {
                    "status": "UNKNOWN", "value": None, "source_ids": []
                }
            },
            "material_access": "gated_link_only",
            "redistribution": "link_only",
            "simulation_score_interpretation": "reference_only_not_formal",
            "limitations": ["Current-year task details are unknown"],
            "activation_gate": "Require a registered current-year official source.",
        }

    def test_validated_rule_requires_validation_ids(self):
        rule = self.valid_rule("READ-TEST-001")
        rule["status"] = "VALIDATED-SH"
        errors = validate_repository(self.make_root([], rules=[rule]))
        self.assertIn("READ-TEST-001: VALIDATED-SH requires validation_ids", errors)

    def test_rule_rejects_absolute_wording(self):
        rule = self.valid_rule("READ-TEST-002")
        rule["student_action"] = "看到原词一定选择该项。"
        errors = validate_repository(self.make_root([], rules=[rule]))
        self.assertIn(
            "READ-TEST-002: student_action contains banned absolute wording: 一定",
            errors,
        )

    def test_rule_rejects_unknown_source(self):
        rule = self.valid_rule("READ-TEST-003")
        rule["source_ids"] = ["SOURCE-MISSING"]
        errors = validate_repository(self.make_root([], rules=[rule]))
        self.assertIn("READ-TEST-003: unknown source id: SOURCE-MISSING", errors)

    def test_rule_requires_error_stages_and_structured_evidence_basis(self):
        rule = self.valid_rule("READ-TEST-EVIDENCE-001")
        rule.pop("error_stage_ids")
        rule.pop("evidence_basis")
        errors = validate_rule_records([rule], set())
        self.assertIn(
            "READ-TEST-EVIDENCE-001: error_stage_ids must not be empty", errors
        )
        self.assertIn(
            "READ-TEST-EVIDENCE-001: evidence_basis must be an object", errors
        )

    def test_rule_rejects_missing_or_unknown_module_taxonomy(self):
        missing = self.valid_rule("READ-TEST-MODULE-001")
        missing.pop("module_id")
        unknown = self.valid_rule("READ-TEST-MODULE-002")
        unknown["module_id"] = "unknown-module"
        unknown["error_stage_ids"] = ["NOT_IN_ANY_TAXONOMY"]

        errors = validate_rule_records([missing, unknown], set())

        self.assertIn(
            "READ-TEST-MODULE-001: module_id must name a known module", errors
        )
        self.assertIn(
            "READ-TEST-MODULE-002: module_id must name a known module", errors
        )

    def test_rule_rejects_empty_and_duplicate_error_stages(self):
        empty = self.valid_rule("READ-TEST-STAGE-EMPTY-001")
        empty["error_stage_ids"] = []
        duplicate = self.valid_rule("READ-TEST-STAGE-DUP-001")
        duplicate["error_stage_ids"] = ["PROMPT", "PROMPT"]

        errors = validate_rule_records([empty, duplicate], set())

        self.assertIn(
            "READ-TEST-STAGE-EMPTY-001: error_stage_ids must not be empty", errors
        )
        self.assertIn(
            "READ-TEST-STAGE-DUP-001: duplicate error_stage_ids", errors
        )

    def test_rule_rejects_malformed_evidence_basis_fields(self):
        cases = (
            ("official", "not-a-list", "evidence_basis.official must be a string list"),
            ("research", [""], "evidence_basis.research must be a string list"),
            ("project_hypothesis", "", "evidence_basis.project_hypothesis must not be empty"),
        )
        for index, (field, value, expected) in enumerate(cases, start=1):
            with self.subTest(field=field):
                rule = self.valid_rule(f"READ-TEST-BASIS-MALFORMED-{index:03d}")
                rule["evidence_basis"] = copy.deepcopy(rule["evidence_basis"])
                rule["evidence_basis"][field] = value
                errors = validate_rule_records([rule], set())
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_rule_rejects_duplicate_overlap_and_undeclared_basis_sources(self):
        rule = self.valid_rule("READ-TEST-BASIS-RELATION-001")
        rule["source_ids"] = ["SOURCE-A"]
        rule["evidence_basis"] = {
            "official": ["SOURCE-A", "SOURCE-A", "SOURCE-EXTRA"],
            "research": ["SOURCE-A"],
            "project_hypothesis": "Test-only operational hypothesis.",
        }

        errors = validate_rule_records(
            [rule], {"SOURCE-A", "SOURCE-EXTRA"}
        )

        self.assertIn(
            "READ-TEST-BASIS-RELATION-001: duplicate evidence_basis.official source",
            errors,
        )
        self.assertIn(
            "READ-TEST-BASIS-RELATION-001: evidence source cannot be both official "
            "and research: SOURCE-A",
            errors,
        )
        self.assertIn(
            "READ-TEST-BASIS-RELATION-001: evidence_basis sources missing from "
            "source_ids: SOURCE-EXTRA",
            errors,
        )

    def test_rule_evidence_labels_require_compatible_basis(self):
        source = self.valid_source("OFFICIAL-OBS", "A2")
        rule = self.valid_rule("READ-TEST-EVIDENCE-002")
        rule["evidence_labels"] = [
            "OFFICIAL-NORM", "RESEARCH-SUPPORTED", "HYPOTHESIS"
        ]
        rule["source_ids"] = ["OFFICIAL-OBS"]
        rule["evidence_basis"] = {
            "official": ["OFFICIAL-OBS"],
            "research": [],
            "project_hypothesis": "The exact operation remains provisional.",
        }
        errors = validate_repository(self.make_root([source], rules=[rule]))
        self.assertIn(
            "READ-TEST-EVIDENCE-002: OFFICIAL-NORM requires A1 official evidence",
            errors,
        )
        self.assertIn(
            "READ-TEST-EVIDENCE-002: RESEARCH-SUPPORTED requires D research "
            "evidence",
            errors,
        )

    def test_research_label_requires_registered_tier_metadata(self):
        rule = self.valid_rule("READ-TEST-RESEARCH-TIER-001")
        rule["evidence_labels"] = ["RESEARCH-SUPPORTED", "HYPOTHESIS"]
        rule["source_ids"] = ["RESEARCH-TEST"]
        rule["evidence_basis"]["research"] = ["RESEARCH-TEST"]

        without_registry = validate_rule_records(
            [rule], {"RESEARCH-TEST"}
        )
        self.assertIn(
            "READ-TEST-RESEARCH-TIER-001: RESEARCH-SUPPORTED requires D "
            "research evidence",
            without_registry,
        )

        source = self.valid_source("RESEARCH-TEST", "B")
        source["paper_status"] = "research_only"
        wrong_tier = validate_rule_records(
            [rule], {"RESEARCH-TEST"}, source_by_id={"RESEARCH-TEST": source}
        )
        self.assertIn(
            "READ-TEST-RESEARCH-TIER-001: RESEARCH-SUPPORTED requires D "
            "research evidence",
            wrong_tier,
        )

        source["source_tier"] = "D"
        valid = validate_rule_records(
            [rule], {"RESEARCH-TEST"}, source_by_id={"RESEARCH-TEST": source}
        )
        self.assertNotIn(
            "READ-TEST-RESEARCH-TIER-001: RESEARCH-SUPPORTED requires D "
            "research evidence",
            valid,
        )

    def test_official_evidence_labels_require_registered_tier_metadata(self):
        norm = self.valid_rule("READ-TEST-OFFICIAL-NORM-001")
        norm["evidence_labels"] = ["OFFICIAL-NORM", "HYPOTHESIS"]
        norm["source_ids"] = ["OFFICIAL-A2"]
        norm["evidence_basis"]["official"] = ["OFFICIAL-A2"]
        observed = self.valid_rule("READ-TEST-OFFICIAL-OBSERVED-001")
        observed["evidence_labels"] = ["OFFICIAL-OBSERVED", "HYPOTHESIS"]
        observed["source_ids"] = ["OFFICIAL-A1"]
        observed["evidence_basis"]["official"] = ["OFFICIAL-A1"]

        without_registry = validate_rule_records(
            [norm, observed], {"OFFICIAL-A1", "OFFICIAL-A2"}
        )
        self.assertIn(
            "READ-TEST-OFFICIAL-NORM-001: OFFICIAL-NORM requires A1 official "
            "evidence",
            without_registry,
        )
        self.assertIn(
            "READ-TEST-OFFICIAL-OBSERVED-001: OFFICIAL-OBSERVED requires A2 "
            "official evidence",
            without_registry,
        )

        source_by_id = {
            "OFFICIAL-A1": self.valid_source("OFFICIAL-A1", "A1"),
            "OFFICIAL-A2": self.valid_source("OFFICIAL-A2", "A2"),
        }
        wrong_tiers = validate_rule_records(
            [norm, observed], set(source_by_id), source_by_id=source_by_id
        )
        self.assertIn(
            "READ-TEST-OFFICIAL-NORM-001: OFFICIAL-NORM requires A1 official "
            "evidence",
            wrong_tiers,
        )
        self.assertIn(
            "READ-TEST-OFFICIAL-OBSERVED-001: OFFICIAL-OBSERVED requires A2 "
            "official evidence",
            wrong_tiers,
        )

    def test_hypothesis_label_cannot_apply_to_the_same_whole_rule_as_official(self):
        rule = self.valid_rule("READ-TEST-LABEL-SCOPE-001")
        rule["evidence_labels"] = ["OFFICIAL-NORM", "HYPOTHESIS"]
        errors = validate_rule_records([rule], set())
        self.assertIn(
            "READ-TEST-LABEL-SCOPE-001: whole-rule HYPOTHESIS cannot also be "
            "OFFICIAL-NORM or OFFICIAL-OBSERVED",
            errors,
        )

    def test_repository_operational_hypotheses_do_not_claim_official_action_labels(self):
        official_labels = {"OFFICIAL-NORM", "OFFICIAL-OBSERVED"}
        for path in sorted((PROJECT_ROOT / "data/rules").glob("*.json")):
            for rule in json.loads(path.read_text(encoding="utf-8")):
                with self.subTest(path=path.name, rule_id=rule["id"]):
                    labels = set(rule["evidence_labels"])
                    if "HYPOTHESIS" in labels:
                        self.assertFalse(labels & official_labels)

    def test_target_exam_reconfirms_score_selection(self):
        exam = json.loads(
            (PROJECT_ROOT / "data/exams/2027.json").read_text(encoding="utf-8")
        )
        self.assertIn("score_selection", exam["requires_2027_confirmation"])

        exam["requires_2027_confirmation"].remove("score_selection")
        errors = validate_repository(self.make_root([], exam=exam))
        self.assertIn(
            "exam 2027: score_selection requires target-year confirmation",
            errors,
        )

    def test_student_facing_numeric_defaults_are_locally_marked_hypotheses(self):
        expected_markers = {
            "full-paper/04-training-loop.md": "3-5 份",
            "language-use/04-training-loop.md": "每日 25-40 分钟",
            "cloze/04-training-loop.md": "30-45 分钟",
            "summary/04-training-loop.md": "30-45 分钟",
            "translation/04-training-loop.md": "每日 30-45 分钟",
        }
        for relative, marker in expected_markers.items():
            with self.subTest(relative=relative):
                text = (
                    PROJECT_ROOT / "docs/handbook/2027" / relative
                ).read_text(encoding="utf-8")
                position = text.index(marker)
                context = text[max(0, position - 180):position + 240]
                self.assertIn("HYPOTHESIS", context)

    def test_cloze_map_marks_minimum_context_as_project_hypothesis(self):
        text = (
            PROJECT_ROOT / "docs/handbook/2027/cloze/01-map.md"
        ).read_text(encoding="utf-8")
        self.assertIn("待验证的诊断单位", text)
        self.assertIn("HYPOTHESIS", text)
        self.assertNotIn("正确的工作单位", text)

    def test_rule_basis_must_classify_every_declared_source(self):
        source = self.valid_source("RESEARCH-TEST", "B")
        rule = self.valid_rule("READ-TEST-EVIDENCE-003")
        rule["source_ids"] = ["RESEARCH-TEST"]
        errors = validate_repository(self.make_root([source], rules=[rule]))
        self.assertIn(
            "READ-TEST-EVIDENCE-003: source_ids missing from evidence_basis: "
            "RESEARCH-TEST",
            errors,
        )

    def test_rule_error_stage_must_belong_to_its_module_map(self):
        rule = self.valid_rule("READ-TEST-STAGE-001")
        rule["module_id"] = "reading"
        rule["error_stage_ids"] = ["DEVICE"]
        errors = validate_rule_records(
            [rule], set(), expected_module_id="reading", expected_prefix="READ-"
        )
        self.assertIn(
            "READ-TEST-STAGE-001: unknown reading error_stage_ids: DEVICE",
            errors,
        )

    def test_repository_rules_have_complete_evidence_contract(self):
        for path in sorted((PROJECT_ROOT / "data/rules").glob("*.json")):
            records = json.loads(path.read_text(encoding="utf-8"))
            for record in records:
                with self.subTest(path=path.name, rule_id=record["id"]):
                    self.assertTrue(record.get("error_stage_ids"))
                    basis = record.get("evidence_basis")
                    self.assertIsInstance(basis, dict)
                    self.assertEqual(
                        {"official", "research", "project_hypothesis"},
                        set(basis),
                    )
                    self.assertEqual(
                        set(record["source_ids"]),
                        set(basis["official"]) | set(basis["research"]),
                    )

    def test_quick_card_references_all_core_rules(self):
        text = (PROJECT_ROOT / "docs/handbook/2027/reading/03-quick-card.md").read_text(
            encoding="utf-8"
        )
        for rule_id in {
            "READ-PROMPT-001",
            "READ-EVIDENCE-001",
            "READ-BRIDGE-001",
            "READ-OPTION-001",
            "READ-MAIN-001",
            "READ-ORDER-001",
        }:
            self.assertIn(rule_id, text)

    def test_beginner_chapter_discloses_provisional_status(self):
        text = (
            PROJECT_ROOT / "docs/handbook/2027/reading/02-sop-beginner.md"
        ).read_text(encoding="utf-8")
        self.assertIn("当前状态：PROVISIONAL", text)
        self.assertIn("这不是官方规定的唯一做题顺序", text)

    def test_case_rejects_unknown_source(self):
        case = self.valid_case("CASE-1", "SOURCE-X")
        errors = validate_repository(self.make_root([], cases=[case]))
        self.assertIn("CASE-1: unknown source id: SOURCE-X", errors)

    def test_analysed_case_requires_question_demands(self):
        source = self.valid_source("SOURCE-B", "B")
        case = self.valid_case("CASE-2", "SOURCE-B")
        case["adjudication_status"] = "ANALYSED"
        errors = validate_repository(self.make_root([source], cases=[case]))
        self.assertIn("CASE-2: ANALYSED requires a non-empty question_demands", errors)

    def test_official_answer_claim_requires_qualified_source(self):
        source = self.valid_source("SOURCE-C", "C")
        case = self.valid_case("CASE-3", "SOURCE-C")
        case["answer_status"] = "official_page"
        errors = validate_repository(self.make_root([source], cases=[case]))
        self.assertIn(
            "CASE-3: official answer status requires A1, A2, or B source evidence",
            errors,
        )

    def test_duplicate_module_ids_are_rejected(self):
        module = self.valid_module("test")
        errors = validate_module_records([module, module], set(), Path("/tmp"))
        self.assertIn("duplicate module id: test", errors)

    def test_available_module_requires_declared_files(self):
        module = self.valid_module("test", completion_status="AVAILABLE")
        with tempfile.TemporaryDirectory() as directory:
            errors = validate_module_records([module], set(), Path(directory))
        self.assertIn("module test: missing rule file: data/rules/test.json", errors)
        self.assertIn(
            "module test: missing handbook file: docs/handbook/2027/test/01-map.md",
            errors,
        )

    def test_module_rejects_unknown_source(self):
        module = self.valid_module("test")
        module["source_ids"] = ["SOURCE-MISSING"]
        errors = validate_module_records([module], set(), Path("/tmp"))
        self.assertIn("module test: unknown source id: SOURCE-MISSING", errors)

    def test_rule_module_must_match_declared_module(self):
        rule = self.valid_rule("LANG-TEST-001")
        rule["module_id"] = "reading"
        errors = validate_rule_records(
            [rule], set(), expected_module_id="language-use", expected_prefix="LANG-"
        )
        self.assertIn("LANG-TEST-001: module_id must be language-use", errors)

    def test_rule_ids_are_unique_across_files(self):
        rule = self.valid_rule("READ-TEST-004")
        seen = set()
        self.assertEqual([], validate_rule_records([rule], set(), seen_rule_ids=seen))
        errors = validate_rule_records([rule], set(), seen_rule_ids=seen)
        self.assertIn("duplicate rule id: READ-TEST-004", errors)

    def test_repository_has_all_required_module_ids(self):
        records = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            {
                "language-use",
                "cloze",
                "reading",
                "summary",
                "translation",
                "writing",
                "listening-speaking",
                "full-paper",
            },
            {record["id"] for record in records},
        )

    def test_language_use_rules_match_the_repository_contract(self):
        path = PROJECT_ROOT / "data/rules/language-use.json"
        self.assertTrue(path.is_file(), "language-use rule file must exist")
        records = json.loads(path.read_text(encoding="utf-8"))
        expected_ids = {
            "LANG-FUNCTION-001",
            "LANG-SKELETON-001",
            "LANG-PREDICATE-001",
            "LANG-NONFINITE-001",
            "LANG-CLAUSE-001",
            "LANG-LEXIS-001",
            "LANG-COHESION-001",
            "LANG-SUBSTITUTE-001",
        }
        self.assertEqual(8, len(records))
        self.assertEqual(expected_ids, {record["id"] for record in records})
        self.assertEqual(
            {"language-use"}, {record.get("module_id") for record in records}
        )
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in records})

    def test_language_use_research_labels_cite_registered_research(self):
        sources = json.loads(
            (PROJECT_ROOT / "data/sources/sources.json").read_text(encoding="utf-8")
        )
        source_ids = {source["id"] for source in sources}
        records = json.loads(
            (PROJECT_ROOT / "data/rules/language-use.json").read_text(encoding="utf-8")
        )
        for record in records:
            research_ids = {
                source_id
                for source_id in record["source_ids"]
                if source_id.startswith("RESEARCH-")
            }
            with self.subTest(rule_id=record["id"]):
                if "RESEARCH-SUPPORTED" in record["evidence_labels"]:
                    self.assertTrue(research_ids)
                    self.assertLessEqual(research_ids, source_ids)

    def test_language_use_map_contains_the_complete_taxonomy(self):
        path = PROJECT_ROOT / "docs/handbook/2027/language-use/01-map.md"
        self.assertTrue(path.is_file(), "language-use taxonomy map must exist")
        text = path.read_text(encoding="utf-8")
        expected_ids = {
            "SLOT",
            "SKELETON",
            "PREDICATE",
            "NONFINITE",
            "CLAUSE",
            "NOMINAL",
            "LEXIS",
            "COHESION",
        }
        sections = re.findall(
            r"^## ([A-Z]+)\b(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL
        )
        self.assertEqual(expected_ids, {taxonomy_id for taxonomy_id, _ in sections})
        for taxonomy_id, section in sections:
            with self.subTest(taxonomy_id=taxonomy_id):
                for field in (
                    "定义",
                    "包括",
                    "不包括",
                    "安全示例",
                    "边界示例",
                    "下一诊断动作",
                ):
                    self.assertIn(f"**{field}：**", section)

    def test_language_use_handbook_contract(self):
        directory = PROJECT_ROOT / "docs/handbook/2027/language-use"
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        rule_ids = {
            "LANG-FUNCTION-001",
            "LANG-SKELETON-001",
            "LANG-PREDICATE-001",
            "LANG-NONFINITE-001",
            "LANG-CLAUSE-001",
            "LANG-LEXIS-001",
            "LANG-COHESION-001",
            "LANG-SUBSTITUTE-001",
        }
        self.assertIn("当前状态：PROVISIONAL", sop)
        for marker in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertIn(marker, sop)
        for rule_id in rule_ids:
            with self.subTest(rule_id=rule_id):
                self.assertIn(rule_id, sop)
                self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in ("闭卷检索", "整句代入", "未见语篇"):
            self.assertIn(phrase, training)

    def test_language_use_is_available_with_complete_handbook(self):
        records = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        language_use = next(record for record in records if record["id"] == "language-use")
        self.assertEqual("AVAILABLE", language_use["completion_status"])

    def test_cloze_rules_match_repository_contract(self):
        path = PROJECT_ROOT / "data/rules/cloze.json"
        self.assertTrue(path.is_file(), "cloze rule file must exist")
        records = json.loads(path.read_text(encoding="utf-8"))
        expected_ids = {
            "CLOZE-FRAME-001",
            "CLOZE-LOCAL-001",
            "CLOZE-RELATION-001",
            "CLOZE-CHAIN-001",
            "CLOZE-STANCE-001",
            "CLOZE-OPTION-001",
            "CLOZE-REREAD-001",
        }
        self.assertEqual(7, len(records))
        self.assertEqual(expected_ids, {record["id"] for record in records})
        self.assertEqual({"cloze"}, {record["module_id"] for record in records})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in records})
        for record in records:
            with self.subTest(rule_id=record["id"]):
                self.assertEqual([], record["validation_ids"])
                if "RESEARCH-SUPPORTED" in record["evidence_labels"]:
                    self.assertTrue(
                        any(source_id.startswith("RESEARCH-") for source_id in record["source_ids"])
                    )

    def test_cloze_map_contains_complete_taxonomy(self):
        path = PROJECT_ROOT / "docs/handbook/2027/cloze/01-map.md"
        self.assertTrue(path.is_file(), "cloze taxonomy map must exist")
        text = path.read_text(encoding="utf-8")
        expected_ids = {
            "SYNTAX",
            "COLLOCATION",
            "REFERENCE",
            "LOGIC",
            "EVENT_CHAIN",
            "SEMANTIC_FIELD",
            "STANCE",
            "GLOBAL_COHERENCE",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL
        )
        self.assertEqual(expected_ids, {taxonomy_id for taxonomy_id, _ in sections})
        for taxonomy_id, section in sections:
            with self.subTest(taxonomy_id=taxonomy_id):
                for field in ("定义", "包括", "排除", "安全示例", "边界示例", "下一动作"):
                    self.assertIn(f"**{field}：**", section)

    def test_cloze_handbook_contract(self):
        directory = PROJECT_ROOT / "docs/handbook/2027/cloze"
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        rule_ids = {
            "CLOZE-FRAME-001",
            "CLOZE-LOCAL-001",
            "CLOZE-RELATION-001",
            "CLOZE-CHAIN-001",
            "CLOZE-STANCE-001",
            "CLOZE-OPTION-001",
            "CLOZE-REREAD-001",
        }
        self.assertIn("当前状态：PROVISIONAL", sop)
        for marker in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertIn(marker, sop)
        for rule_id in rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in ("保留首次选择", "证据层级", "未见篇章", "全文回读"):
            self.assertIn(phrase, training)

    def test_cloze_is_available_with_complete_handbook(self):
        records = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        cloze = next(record for record in records if record["id"] == "cloze")
        self.assertEqual("AVAILABLE", cloze["completion_status"])

    def test_productive_skills_release_navigation(self):
        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        status_by_id = {record["id"]: record["completion_status"] for record in modules}
        for module_id in (
            "reading", "language-use", "cloze", "summary", "translation", "writing",
            "listening-speaking", "full-paper",
        ):
            self.assertEqual("AVAILABLE", status_by_id[module_id])
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        system_map = (
            PROJECT_ROOT / "docs/handbook/2027/01-system-map.md"
        ).read_text(encoding="utf-8")
        for relative in (
            "reading/03-quick-card.md",
            "language-use/03-quick-card.md",
            "cloze/03-quick-card.md",
            "summary/03-quick-card.md",
            "translation/03-quick-card.md",
            "writing/03-quick-card.md",
            "listening-speaking/03-quick-card.md",
            "full-paper/03-quick-card.md",
        ):
            self.assertIn(relative, readme)
            self.assertIn(relative, system_map)
        self.assertIn("AVAILABLE", system_map)
        self.assertNotIn("PLANNED", system_map)
        changelog = (PROJECT_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        for text in (readme, system_map, changelog):
            self.assertIn("2027.1.0-PROVISIONAL", text)
        self.assertIn("scripts/summarize_subjective.py", readme)

    def test_rubric_rejects_duplicate_ids(self):
        rubric = self.valid_rubric()
        errors = validate_rubric_records(
            [rubric, rubric], set(), {"summary"}
        )
        self.assertIn("duplicate rubric id: RUBRIC-TEST-001", errors)

    def test_rubric_rejects_unknown_module_and_source(self):
        rubric = self.valid_rubric(module_id="unknown")
        rubric["source_ids"] = ["SOURCE-MISSING"]
        errors = validate_rubric_records([rubric], set(), {"summary"})
        self.assertIn("RUBRIC-TEST-001: unknown module id: unknown", errors)
        self.assertIn("RUBRIC-TEST-001: unknown source id: SOURCE-MISSING", errors)

    def test_official_rubric_requires_official_scoring_source(self):
        rubric = self.valid_rubric()
        rubric["official"] = True
        rubric["source_ids"] = ["SOURCE-1"]
        errors = validate_rubric_records([rubric], {"SOURCE-1"}, {"summary"})
        self.assertIn(
            "RUBRIC-TEST-001: official rubric requires an official scoring source",
            errors,
        )

    def test_rubric_requires_dimensions_disclaimer_and_valid_bounds(self):
        rubric = self.valid_rubric()
        rubric["dimensions"] = []
        rubric["disclaimer"] = ""
        errors = validate_rubric_records([rubric], set(), {"summary"})
        self.assertIn("RUBRIC-TEST-001: dimensions must not be empty", errors)
        self.assertIn("RUBRIC-TEST-001: disclaimer must identify non-official status", errors)

        rubric = self.valid_rubric()
        rubric["dimensions"][0]["min_score"] = 5
        rubric["dimensions"][0]["max_score"] = 4
        errors = validate_rubric_records([rubric], set(), {"summary"})
        self.assertIn("RUBRIC-TEST-001/TASK: invalid score bounds", errors)

    def test_task_profiles_reject_unknown_sources_and_cross_era_structure_reuse(self):
        post = self.valid_task_profile()
        historical = self.valid_task_profile("PROFILE-PRE", era="PRE_2025")
        historical["structure_id"] = post["structure_id"]
        errors = validate_task_profiles([post, historical], set())
        self.assertIn("PROFILE-POST: unknown source id: SOURCE-1", errors)
        self.assertIn(
            "structure id STRUCTURE-PROFILE-POST cannot span PRE_2025 and 2025_PLUS",
            errors,
        )

    def test_task_profiles_keep_unknown_fields_empty_and_confirmed_fields_sourced(self):
        profile = self.valid_task_profile()
        profile["task_fields"] = {
            "task_count": {
                "status": "UNKNOWN", "value": 4, "source_ids": []
            },
            "replay_policy": {
                "status": "CONFIRMED", "value": "once", "source_ids": []
            },
        }
        errors = validate_task_profiles([profile], {"SOURCE-1"})
        self.assertIn(
            "PROFILE-POST/task_count: UNKNOWN field must have null value", errors
        )
        self.assertIn(
            "PROFILE-POST/replay_policy: CONFIRMED field requires source_ids",
            errors,
        )

    def test_task_profiles_reject_formal_simulation_score_and_gated_copying(self):
        profile = self.valid_task_profile()
        profile["simulation_score_interpretation"] = "formal_score"
        profile["redistribution"] = "allowed"
        errors = validate_task_profiles([profile], {"SOURCE-1"})
        self.assertIn(
            "PROFILE-POST: simulation score cannot be formal_score", errors
        )
        self.assertIn(
            "PROFILE-POST: gated material access requires link_only", errors
        )

    def test_repository_contains_three_non_official_training_rubrics(self):
        path = PROJECT_ROOT / "data/rubrics/rubrics.json"
        self.assertTrue(path.is_file())
        records = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(
            {
                "RUBRIC-SUMMARY-TRAINING-001",
                "RUBRIC-TRANSLATION-TRAINING-001",
                "RUBRIC-WRITING-TRAINING-001",
            },
            {record["id"] for record in records},
        )
        self.assertTrue(all(record["official"] is False for record in records))
        self.assertTrue(all(record["official_score_conversion"] is None for record in records))

    def test_summary_module_contract(self):
        rules_path = PROJECT_ROOT / "data/rules/summary.json"
        self.assertTrue(rules_path.is_file())
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        expected_rule_ids = {
            "SUM-TASK-001",
            "SUM-PROPOSITION-001",
            "SUM-RELATION-001",
            "SUM-SELECT-001",
            "SUM-COMPRESS-001",
            "SUM-REBUILD-001",
            "SUM-AUDIT-001",
        }
        self.assertEqual(7, len(rules))
        self.assertEqual(expected_rule_ids, {record["id"] for record in rules})
        self.assertEqual({"summary"}, {record["module_id"] for record in rules})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in rules})

        directory = PROJECT_ROOT / "docs/handbook/2027/summary"
        task_map = (directory / "01-map.md").read_text(encoding="utf-8")
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        map_ids = {
            "PURPOSE", "PROPOSITION", "RELATION", "SELECTION", "COMPRESSION",
            "PARAPHRASE", "FIDELITY", "LENGTH",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)", task_map, flags=re.MULTILINE | re.DOTALL
        )
        self.assertEqual(map_ids, {section_id for section_id, _ in sections})
        self.assertIn("当前状态：PROVISIONAL", sop)
        self.assertIn("非官方评分细则", sop)
        for rule_id in expected_rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in ("逐句删词", "长串照抄", "个人评论", "同义词"):
            self.assertIn(phrase, sop)
        for phrase in ("双评", "未见材料", "忠实度"):
            self.assertIn(phrase, training)

        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        summary = next(record for record in modules if record["id"] == "summary")
        self.assertEqual("AVAILABLE", summary["completion_status"])

    def test_translation_module_contract(self):
        rules_path = PROJECT_ROOT / "data/rules/translation.json"
        self.assertTrue(rules_path.is_file())
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        expected_rule_ids = {
            "TRANS-MEANING-001",
            "TRANS-CHUNK-001",
            "TRANS-PREDICATE-001",
            "TRANS-RELATION-001",
            "TRANS-GENERATE-001",
            "TRANS-BACKCHECK-001",
            "TRANS-EDIT-001",
        }
        self.assertEqual(7, len(rules))
        self.assertEqual(expected_rule_ids, {record["id"] for record in rules})
        self.assertEqual({"translation"}, {record["module_id"] for record in rules})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in rules})

        directory = PROJECT_ROOT / "docs/handbook/2027/translation"
        task_map = (directory / "01-map.md").read_text(encoding="utf-8")
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        map_ids = {
            "MEANING", "CHUNK", "PREDICATE", "RELATION", "STRUCTURE",
            "COLLOCATION", "REGISTER", "BACKCHECK",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)",
            task_map,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(map_ids, {section_id for section_id, _ in sections})
        self.assertIn("当前状态：PROVISIONAL", sop)
        self.assertIn("非官方评分细则", sop)
        self.assertIn(
            "拆信息块 -> 定主干谓语 -> 标逻辑 -> 选结构 -> 分块生成 -> 合并 -> 回译核义 -> 编辑",
            sop,
        )
        for label in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertGreaterEqual(sop.count(label), 7)
        for rule_id in expected_rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in ("逐字对应", "不宣称唯一标准译文"):
            self.assertIn(phrase, sop)
        for phrase in ("两个可接受变体", "未见中文题面", "最早错误阶段"):
            self.assertIn(phrase, training)

        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        translation = next(record for record in modules if record["id"] == "translation")
        self.assertEqual("AVAILABLE", translation["completion_status"])

    def test_writing_module_contract(self):
        rules_path = PROJECT_ROOT / "data/rules/writing.json"
        self.assertTrue(rules_path.is_file())
        rules = json.loads(rules_path.read_text(encoding="utf-8"))
        expected_rule_ids = {
            "WRITE-TASK-001",
            "WRITE-CONTENT-001",
            "WRITE-READER-001",
            "WRITE-STRUCTURE-001",
            "WRITE-DRAFT-001",
            "WRITE-COHESION-001",
            "WRITE-EDIT-001",
            "WRITE-AUDIT-001",
        }
        self.assertEqual(8, len(rules))
        self.assertEqual(expected_rule_ids, {record["id"] for record in rules})
        self.assertEqual({"writing"}, {record["module_id"] for record in rules})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in rules})

        directory = PROJECT_ROOT / "docs/handbook/2027/writing"
        task_map = (directory / "01-map.md").read_text(encoding="utf-8")
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        map_ids = {
            "TASK", "READER", "PURPOSE", "CONTENT", "ORGANIZATION",
            "COHESION", "LANGUAGE", "REGISTER", "REVISION",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)",
            task_map,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(map_ids, {section_id for section_id, _ in sections})
        self.assertIn("当前状态：PROVISIONAL", sop)
        self.assertIn("非官方评分细则", sop)
        self.assertIn(
            "拆任务 -> 建内容清单 -> 选语域 -> 组织功能段 -> 起草 -> 连贯检查 -> 语言编辑 -> 任务复核",
            sop,
        )
        for label in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertGreaterEqual(sop.count(label), 8)
        for rule_id in expected_rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in ("拒绝万能整篇模板", "高级词数量", "先核对全部题面要求"):
            self.assertIn(phrase, sop)
        for phrase in ("计划稿", "首次完整稿", "修订稿", "延迟未见题面"):
            self.assertIn(phrase, training)

        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        writing = next(record for record in modules if record["id"] == "writing")
        self.assertEqual("AVAILABLE", writing["completion_status"])

    def test_listening_speaking_module_contract(self):
        profiles = json.loads(
            (PROJECT_ROOT / "data/task-profiles/listening-speaking.json").read_text(
                encoding="utf-8"
            )
        )
        profile_by_id = {record["id"]: record for record in profiles}
        self.assertEqual(
            {"SH-2025PLUS-ABILITY-BASELINE", "SH-PRE2025-HISTORICAL"},
            set(profile_by_id),
        )
        current = profile_by_id["SH-2025PLUS-ABILITY-BASELINE"]
        self.assertEqual("2025_PLUS", current["era"])
        self.assertEqual(
            {"UNKNOWN"},
            {field["status"] for field in current["task_fields"].values()},
        )
        self.assertTrue(
            all(field["value"] is None for field in current["task_fields"].values())
        )
        self.assertEqual("link_only", current["redistribution"])
        self.assertEqual(
            "reference_only_not_formal",
            current["simulation_score_interpretation"],
        )

        rules = json.loads(
            (PROJECT_ROOT / "data/rules/listening-speaking.json").read_text(
                encoding="utf-8"
            )
        )
        expected_rule_ids = {
            "LS-PREVIEW-001",
            "LS-LISTEN-001",
            "LS-NOTE-001",
            "LS-RECOVER-001",
            "LS-PLAN-001",
            "LS-DELIVER-001",
            "LS-REVIEW-001",
            "LS-DEVICE-001",
        }
        self.assertEqual(8, len(rules))
        self.assertEqual(expected_rule_ids, {record["id"] for record in rules})
        self.assertEqual({"listening-speaking"}, {record["module_id"] for record in rules})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in rules})
        source_ids = {
            record["id"]
            for record in json.loads(
                (PROJECT_ROOT / "data/sources/sources.json").read_text(encoding="utf-8")
            )
        }
        for record in rules:
            if "RESEARCH-SUPPORTED" in record["evidence_labels"]:
                research_ids = {
                    source_id
                    for source_id in record["source_ids"]
                    if source_id.startswith("RESEARCH-")
                }
                self.assertTrue(research_ids)
                self.assertLessEqual(research_ids, source_ids)

        directory = PROJECT_ROOT / "docs/handbook/2027/listening-speaking"
        task_map = (directory / "01-map.md").read_text(encoding="utf-8")
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        materials = (
            PROJECT_ROOT / "docs/validation/listening-speaking-materials.md"
        ).read_text(encoding="utf-8")
        map_ids = {
            "PREVIEW", "GIST", "DETAIL", "RELATION", "NOTE", "MEMORY",
            "PRONUNCIATION", "CONTENT", "FLUENCY", "REPAIR", "DEVICE",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)",
            task_map,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(map_ids, {section_id for section_id, _ in sections})
        self.assertIn("当前状态：PROVISIONAL", sop)
        self.assertIn("听力分支", sop)
        self.assertIn("口语分支", sop)
        for label in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertGreaterEqual(sop.count(label), 8)
        for rule_id in expected_rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in (
            "有回放训练", "无回放训练", "自我录音", "可懂度", "设备与环境演练"
        ):
            self.assertIn(phrase, training)
        for phrase in ("不得绕过", "link_only", "不等于正式成绩"):
            self.assertIn(phrase, materials)

        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        module = next(record for record in modules if record["id"] == "listening-speaking")
        self.assertEqual("AVAILABLE", module["completion_status"])

    def test_full_paper_module_contract(self):
        rules = json.loads(
            (PROJECT_ROOT / "data/rules/full-paper.json").read_text(encoding="utf-8")
        )
        expected_rule_ids = {
            "PAPER-VERSION-001",
            "PAPER-BASELINE-001",
            "PAPER-BUDGET-001",
            "PAPER-ORDER-001",
            "PAPER-STOPLOSS-001",
            "PAPER-CHECK-001",
            "PAPER-REVIEW-001",
            "PAPER-TWO-CHANCE-001",
        }
        self.assertEqual(8, len(rules))
        self.assertEqual(expected_rule_ids, {record["id"] for record in rules})
        self.assertEqual({"full-paper"}, {record["module_id"] for record in rules})
        self.assertEqual({"PROVISIONAL"}, {record["status"] for record in rules})
        two_chance = next(
            record for record in rules if record["id"] == "PAPER-TWO-CHANCE-001"
        )
        self.assertLessEqual(
            {"SHEDU-GAOKAO-2026", "SHMEEA-SPRING-2026"},
            set(two_chance["source_ids"]),
        )

        directory = PROJECT_ROOT / "docs/handbook/2027/full-paper"
        task_map = (directory / "01-map.md").read_text(encoding="utf-8")
        sop = (directory / "02-sop-beginner.md").read_text(encoding="utf-8")
        card = (directory / "03-quick-card.md").read_text(encoding="utf-8")
        training = (directory / "04-training-loop.md").read_text(encoding="utf-8")
        map_ids = {
            "VERSION", "BASELINE", "BUDGET", "ORDER", "STOPLOSS",
            "COMPLETION", "CHECK", "RECOVERY", "SECOND_ATTEMPT",
        }
        sections = re.findall(
            r"^## ([A-Z_]+)\b(.*?)(?=^## |\Z)",
            task_map,
            flags=re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(map_ids, {section_id for section_id, _ in sections})
        self.assertIn("当前状态：PROVISIONAL", sop)
        self.assertIn(
            "核版本 -> 载入个人预算 -> 执行允许的模块顺序 -> 单项停损 -> 保全完成 -> 证据检查 -> 整卷复盘 -> 下一机会决策",
            sop,
        )
        for label in ("触发", "动作", "停止条件", "回退", "安全示例", "误用示例"):
            self.assertGreaterEqual(sop.count(label), 8)
        for rule_id in expected_rule_ids:
            self.assertIn(rule_id, sop)
            self.assertIn(rule_id, card)
        self.assertLessEqual(len(card.splitlines()), 120)
        for phrase in (
            "不发布内部模块分值表", "不预测一月或六月更简单", "2026 官方基线",
            "SHEDU-GAOKAO-2026", "SHMEEA-SPRING-2026",
        ):
            self.assertIn(phrase, sop)
        for phrase in ("零份整卷", "3-5 份", "可比首次整卷", "少于 3 份", "回滚条件"):
            self.assertIn(phrase, training)

        template = PROJECT_ROOT / "templates/full-paper-budget.csv"
        lines = template.read_text(encoding="utf-8").splitlines()
        self.assertEqual(
            [
                "profile_id", "exam_year", "module", "planned_seconds",
                "actual_seconds", "items_attempted", "items_completed", "score",
                "max_score", "confidence_note", "next_adjustment",
            ],
            lines[0].split(","),
        )
        self.assertEqual(1, len(lines))

        modules = json.loads(
            (PROJECT_ROOT / "data/modules/modules.json").read_text(encoding="utf-8")
        )
        module = next(record for record in modules if record["id"] == "full-paper")
        self.assertEqual("AVAILABLE", module["completion_status"])

    def test_full_paper_rejects_affirmative_unsupported_prescriptions(self):
        directory = PROJECT_ROOT / "docs/handbook/2027/full-paper"
        rules = json.loads(
            (PROJECT_ROOT / "data/rules/full-paper.json").read_text(encoding="utf-8")
        )
        handbook_lines = []
        for path in sorted(directory.glob("*.md")):
            handbook_lines.extend(path.read_text(encoding="utf-8").splitlines())
        lines = [record["student_action"] for record in rules] + handbook_lines
        boundary_markers = (
            "不", "不得", "不能", "未知", "未确认", "待确认", "误用", "排除",
        )
        affirmative_lines = [
            line for line in lines if not any(marker in line for marker in boundary_markers)
        ]
        banned_patterns = (
            r"(?:阅读|语言运用|完形|概要|翻译|写作|听说).{0,20}\d+\s*(?:分|分钟)",
            r"(?:所有人|所有考生|统一).{0,20}(?:先做|后做)",
            r"(?:一月|六月).{0,12}(?:更简单|更容易|更难)",
        )
        for line in affirmative_lines:
            for pattern in banned_patterns:
                with self.subTest(line=line, pattern=pattern):
                    self.assertNotRegex(line, pattern)

        sop_lines = (directory / "02-sop-beginner.md").read_text(
            encoding="utf-8"
        ).splitlines()
        self.assertTrue(
            any(
                "SHEDU-GAOKAO-2026" in line
                and "2026" in line
                and "取较好一次" in line
                and "2027" in line
                and "确认" in line
                for line in sop_lines
            ),
            "The exact 2026 higher-score baseline must share a line with its "
            "official source and the 2027 confirmation boundary.",
        )

    def test_full_paper_stoploss_has_locked_interface_fallback(self):
        rules = json.loads(
            (PROJECT_ROOT / "data/rules/full-paper.json").read_text(encoding="utf-8")
        )
        stoploss = next(
            record for record in rules if record["id"] == "PAPER-STOPLOSS-001"
        )
        self.assertIn("界面明确允许", stoploss["student_action"])
        self.assertIn("固定流程", stoploss["fallback"])
        self.assertNotIn("最后", stoploss["fallback"])

    def test_complete_student_navigation_contract(self):
        handbook = PROJECT_ROOT / "docs/handbook/2027"
        paths = {
            "diagnostic": handbook / "02-diagnostic-start.md",
            "cycle": handbook / "03-daily-weekly-cycle.md",
            "twelve_week": handbook / "04-twelve-week-path.md",
            "exam_day": handbook / "05-exam-day.md",
        }
        for name, path in paths.items():
            with self.subTest(name=name):
                self.assertTrue(path.is_file(), f"missing student navigation: {path}")
                self.assertIn(
                    "当前状态：PROVISIONAL", path.read_text(encoding="utf-8")
                )

        diagnostic = paths["diagnostic"].read_text(encoding="utf-8")
        for phrase in (
            "零份个人数据", "来源、年份和答案状态", "templates/attempts.csv",
            "一个主要错误阶段", "主观题", "没有可靠答案", "不能预测高考分数",
        ):
            self.assertIn(phrase, diagnostic)

        cycle = paths["cycle"].read_text(encoding="utf-8")
        for phrase in (
            "闭卷检索", "间隔复习", "未见迁移", "高信心错误",
            "每周最多更新一个个人默认动作", "漏一天", "漏一周",
        ):
            self.assertIn(phrase, cycle)

        twelve_week = paths["twelve_week"].read_text(encoding="utf-8")
        for phrase in (
            "可调整工作量", "不是通用最优周期", "进入检查", "退出检查",
            "漏周回退", "第 1-3 周", "第 4-6 周", "第 7-9 周", "第 10-12 周",
        ):
            self.assertIn(phrase, twelve_week)

        exam_day = paths["exam_day"].read_text(encoding="utf-8")
        for phrase in (
            "只使用已确认的整体时长", "个人模块预算", "00-exam-map.md",
            "2027 细节未知", "按题面和监考指令", "不使用内部模块分值表",
        ):
            self.assertIn(phrase, exam_day)

        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        system_map = (handbook / "01-system-map.md").read_text(encoding="utf-8")
        for relative in (
            "02-diagnostic-start.md", "03-daily-weekly-cycle.md",
            "04-twelve-week-path.md", "05-exam-day.md",
        ):
            self.assertIn(relative, readme)
            self.assertIn(relative, system_map)
        for module in (
            "reading", "language-use", "cloze", "summary", "translation",
            "writing", "listening-speaking", "full-paper",
        ):
            self.assertIn(f"{module}/03-quick-card.md", system_map)


if __name__ == "__main__":
    unittest.main()
