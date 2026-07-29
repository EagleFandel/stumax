import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import stumax_os
from stumax_os.release import audit_release


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = "2027.1.0-PROVISIONAL"
EXPECTED_PACKAGE_VERSION = "2027.1.0"
MODULE_PREFIXES = {
    "language-use": "LANG-",
    "cloze": "CLOZE-",
    "reading": "READ-",
    "summary": "SUM-",
    "translation": "TRANS-",
    "writing": "WRITE-",
    "listening-speaking": "LS-",
    "full-paper": "PAPER-",
}
MODULE_ERROR_STAGES = {
    "language-use": "SLOT",
    "cloze": "SYNTAX",
    "reading": "PROMPT",
    "summary": "PURPOSE",
    "translation": "MEANING",
    "writing": "TASK",
    "listening-speaking": "PREVIEW",
    "full-paper": "VERSION",
}
RELEASE_CONTRACTS = {
    "known_external_blockers": [
        "2027 official administration, timing, opportunities, task structure, and scoring details remain unconfirmed",
        "No legally usable frozen Shanghai formal-exam validation corpus with authoritative keys is registered",
        "Official 2027 subjective-task rubrics are unavailable; project rubrics remain training-only",
        "Official listening-speaking simulations are gated and remain link-only",
    ],
    "evidence_contracts": [
        "Each public rule declares its ID, status, sources, applicability boundary, fallback, failure modes, evidence basis, counterexample search, and validation IDs.",
        "All public rules remain PROVISIONAL until their Shanghai-specific validation evidence is registered.",
        "Research sources use tier D and canonical publisher/venue metadata; official background sources do not upgrade whole operational rules beyond HYPOTHESIS.",
        "Public materials remain link-only unless redistribution permission is confirmed; private materials remain Git-ignored.",
        "Attempt metrics separate validation-eligible official or human-adjudicated answers from third-party practice and exclude unknown keys from score denominators.",
    ],
    "rejected_heuristics": [
        "Answer length, answer-position distribution, original-word recurrence, first-and-last-sentence-only main-idea, and absolute-word elimination are not answer rules.",
        "Question-first is a personal A/B choice, not a universal default.",
        "Comma or suffix algorithms, Chinese word-for-word translation, fixed-collocation-only selection, local-window-only cloze, polarity-only cloze, high-frequency-word guessing, whole-essay templates, and official-score conversion from training rubrics are rejected.",
    ],
    "validated_sh_requirements": [
        "Verify legal access, source identity, and authoritative answers for every Shanghai formal-exam item used.",
        "Split complete passages or papers into development, tuning, and frozen validation sets.",
        "Pre-register minimum sample size, effect threshold, harm threshold, and withdrawal conditions before viewing frozen results.",
        "Complete independent double annotation, record disagreements, and obtain final human adjudication; AI cannot override official answers or adjudications.",
        "Demonstrate transfer on delayed unseen materials; repeated seen items do not count as transfer.",
        "Register a frozen validation ID, counterexample record, applicability boundary, and fallback for every rule proposed for upgrade.",
        "Re-run content validation and the full test suite with no overall or task-level harm above the pre-registered threshold.",
    ],
}


class ReleaseAuditTests(unittest.TestCase):
    def test_repository_release_identifiers_are_consistent(self):
        release = self.read_json(PROJECT_ROOT / "data/release.json")
        readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
        system_map = (
            PROJECT_ROOT / "docs/handbook/2027/01-system-map.md"
        ).read_text(encoding="utf-8")
        changelog = (PROJECT_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        rubrics = self.read_json(PROJECT_ROOT / "data/rubrics/rubrics.json")

        readme_release_lines = [
            line for line in readme.splitlines() if "当前发布为" in line
        ]
        system_release_lines = [
            line for line in system_map.splitlines() if line.startswith("> 当前发布：")
        ]
        changelog_releases = [
            line for line in changelog.splitlines() if line.startswith("## ")
        ]

        self.assertEqual(EXPECTED_VERSION, release["version"])
        self.assertEqual(EXPECTED_VERSION, stumax_os.release.EXPECTED_RELEASE_VERSION)
        self.assertEqual(1, len(readme_release_lines))
        self.assertIn(f"当前发布为 `{EXPECTED_VERSION}`", readme_release_lines[0])
        self.assertEqual(1, len(system_release_lines))
        self.assertTrue(
            system_release_lines[0].startswith(
                f"> 当前发布：`{EXPECTED_VERSION}`。"
            )
        )
        self.assertTrue(
            changelog_releases[0].startswith(f"## {EXPECTED_VERSION} - ")
        )
        self.assertEqual(EXPECTED_PACKAGE_VERSION, stumax_os.__version__)
        self.assertEqual({"2027.0.3"}, {rubric["version"] for rubric in rubrics})

    def make_valid_root(self):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        self.addCleanup(temp.cleanup)
        (root / "data/sources").mkdir(parents=True)
        (root / "data/sources/sources.json").write_text("[]", encoding="utf-8")

        release = {
            "version": EXPECTED_VERSION,
            "target_year": 2027,
            "baseline_year": 2026,
            "status": "PROVISIONAL",
            "required_module_ids": list(MODULE_PREFIXES),
            "required_commands": ["python3 scripts/validate_content.py"],
        }
        release.update(RELEASE_CONTRACTS)
        release_path = root / "data/release.json"
        release_path.write_text(json.dumps(release), encoding="utf-8")

        modules = []
        system_links = []
        for module_id, prefix in MODULE_PREFIXES.items():
            rule_path = Path("data/rules") / f"{module_id}.json"
            handbook_files = [
                Path("docs/handbook/2027") / module_id / name
                for name in (
                    "01-map.md", "02-sop-beginner.md", "03-quick-card.md",
                    "04-training-loop.md",
                )
            ]
            modules.append(
                {
                    "id": module_id,
                    "title": module_id,
                    "status": "PROVISIONAL",
                    "completion_status": "AVAILABLE",
                    "target_exam_year": 2027,
                    "baseline_year": 2026,
                    "officially_observed": False,
                    "source_ids": [],
                    "rule_file": str(rule_path),
                    "rule_prefix": prefix,
                    "handbook_files": [str(path) for path in handbook_files],
                    "limitations": ["Test limitation"],
                    "fallback": "Return to confirmed evidence.",
                }
            )
            absolute_rule_path = root / rule_path
            absolute_rule_path.parent.mkdir(parents=True, exist_ok=True)
            rule_id = f"{prefix}TEST-001"
            rules = [
                {
                    "id": rule_id,
                    "module_id": module_id,
                    "title": "Test rule",
                    "student_action": "Compare the prompt with the evidence.",
                    "status": "PROVISIONAL",
                    "evidence_labels": ["HYPOTHESIS"],
                    "source_ids": [],
                    "applies_when": ["Evidence is available"],
                    "not_when": ["Evidence is missing"],
                    "fallback": "Return to the prompt.",
                    "failure_modes": ["Ignoring evidence"],
                    "error_stage_ids": [MODULE_ERROR_STAGES[module_id]],
                    "evidence_basis": {
                        "official": [],
                        "research": [],
                        "project_hypothesis": "Test-only hypothesis.",
                    },
                    "known_example_ids": [],
                    "counterexample_search": {
                        "scope": "test fixture", "result": "No claim made."
                    },
                    "validation_ids": [],
                    "version": EXPECTED_VERSION,
                }
            ]
            absolute_rule_path.write_text(json.dumps(rules), encoding="utf-8")
            for handbook_path in handbook_files:
                absolute = root / handbook_path
                absolute.parent.mkdir(parents=True, exist_ok=True)
                absolute.write_text(f"# {module_id}\n\n`{rule_id}`\n", encoding="utf-8")
                relative = handbook_path.relative_to("docs/handbook/2027")
                system_links.append(f"[{module_id} {handbook_path.name}]({relative})")

        modules_path = root / "data/modules/modules.json"
        modules_path.parent.mkdir(parents=True, exist_ok=True)
        modules_path.write_text(json.dumps(modules), encoding="utf-8")
        system_map = root / "docs/handbook/2027/01-system-map.md"
        system_map.parent.mkdir(parents=True, exist_ok=True)
        system_map.write_text("\n".join(system_links) + "\n", encoding="utf-8")
        return root

    def read_json(self, path):
        return json.loads(path.read_text(encoding="utf-8"))

    def write_json(self, path, value):
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_valid_minimal_release_passes(self):
        root = self.make_valid_root()
        self.assertEqual([], audit_release(root, EXPECTED_VERSION))

    def test_required_release_contract_fields_cannot_be_removed(self):
        for field in RELEASE_CONTRACTS:
            with self.subTest(field=field):
                root = self.make_valid_root()
                path = root / "data/release.json"
                release = self.read_json(path)
                release.pop(field)
                self.write_json(path, release)
                self.assertIn(
                    f"release: invalid {field}",
                    audit_release(root, EXPECTED_VERSION),
                )

    def test_required_release_contract_clauses_cannot_be_weakened(self):
        for field, clauses in RELEASE_CONTRACTS.items():
            for missing_clause in clauses:
                with self.subTest(field=field, missing_clause=missing_clause):
                    root = self.make_valid_root()
                    path = root / "data/release.json"
                    release = self.read_json(path)
                    release[field] = [
                        clause for clause in clauses if clause != missing_clause
                    ]
                    self.write_json(path, release)
                    self.assertIn(
                        f"release: missing required {field} clause: {missing_clause}",
                        audit_release(root, EXPECTED_VERSION),
                    )

    def test_planned_module_is_rejected(self):
        root = self.make_valid_root()
        path = root / "data/modules/modules.json"
        modules = self.read_json(path)
        modules[-1]["completion_status"] = "PLANNED"
        self.write_json(path, modules)
        self.assertIn(
            "release: required module is not AVAILABLE: full-paper",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_missing_system_map_handbook_link_is_rejected(self):
        root = self.make_valid_root()
        path = root / "docs/handbook/2027/01-system-map.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
        self.assertIn(
            "release: system map missing handbook link: "
            "docs/handbook/2027/full-paper/04-training-loop.md",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_stale_release_version_is_rejected(self):
        root = self.make_valid_root()
        path = root / "data/release.json"
        release = self.read_json(path)
        release["version"] = "2027.0.3-PROVISIONAL"
        self.write_json(path, release)
        self.assertIn(
            "release: version mismatch: expected 2027.1.0-PROVISIONAL, "
            "found 2027.0.3-PROVISIONAL",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_quick_card_over_120_lines_is_rejected(self):
        root = self.make_valid_root()
        path = root / "docs/handbook/2027/full-paper/03-quick-card.md"
        path.write_text("line\n" * 121, encoding="utf-8")
        self.assertIn(
            "release: quick card exceeds 120 lines: "
            "docs/handbook/2027/full-paper/03-quick-card.md",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_non_ignored_private_material_is_rejected(self):
        root = self.make_valid_root()
        subprocess.run(
            ["git", "init", "-q"], cwd=root, check=True, capture_output=True
        )
        path = root / "private/materials/paper.pdf"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"private test material")
        self.assertIn(
            "release: private material is not ignored: private/materials/paper.pdf",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_banned_student_instruction_is_rejected(self):
        root = self.make_valid_root()
        path = root / "data/rules/reading.json"
        rules = self.read_json(path)
        rules[0]["student_action"] = "看到原词一定选择。"
        self.write_json(path, rules)
        self.assertIn(
            "release: banned absolute wording in student_action: "
            "READ-TEST-001: 一定",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_unknown_rule_status_is_rejected(self):
        root = self.make_valid_root()
        path = root / "data/rules/reading.json"
        rules = self.read_json(path)
        rules[0]["status"] = "UNREVIEWED"
        self.write_json(path, rules)
        self.assertIn(
            "release: unpublished rule status: READ-TEST-001: UNREVIEWED",
            audit_release(root, EXPECTED_VERSION),
        )

    def test_validate_content_runs_release_audit_only_when_manifest_exists(self):
        root = self.make_valid_root()
        script = PROJECT_ROOT / "scripts/validate_content.py"
        completed = subprocess.run(
            [sys.executable, str(script)], cwd=root, capture_output=True, text=True
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertIn("Content validation passed", completed.stdout)

        release_path = root / "data/release.json"
        release = self.read_json(release_path)
        release["version"] = "2027.0.3-PROVISIONAL"
        self.write_json(release_path, release)
        completed = subprocess.run(
            [sys.executable, str(script)], cwd=root, capture_output=True, text=True
        )
        self.assertEqual(1, completed.returncode)
        self.assertIn("ERROR: release: version mismatch", completed.stdout)

        release_path.unlink()
        completed = subprocess.run(
            [sys.executable, str(script)], cwd=root, capture_output=True, text=True
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertNotIn("release:", completed.stdout)


if __name__ == "__main__":
    unittest.main()
