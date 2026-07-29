# Shanghai Gaokao English OS Reading Pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the evidence registry, 2027 exam map, beginner-readable reading SOP, quick-reference card, case intake workflow, and error-feedback loop for the first usable Shanghai Gaokao English OS pilot.

**Architecture:** Store claims and rules as versioned JSON records, publish student-facing material as Markdown, and enforce provenance and maturity constraints with a dependency-free Python validator. Public files contain links, metadata, short necessary quotations, and original analysis; legally obtained full papers remain in a Git-ignored private directory.

**Tech Stack:** Markdown, JSON, CSV, Python 3.9 standard library, `unittest`, Git.

## Global Constraints

- Target exam is the 2027 Shanghai autumn Gaokao English exam.
- Use the 2026 official structure only as a provisional baseline until 2027 official policy is published.
- Every score, duration, exam opportunity, and structural fact must reference an official source record.
- Never present an unofficial answer, teacher interpretation, third-party upload, or AI output as official.
- Public files may contain source links, metadata, necessary short quotations, and original analysis; they may not mirror unlicensed full papers, audio, images, or commercial explanations.
- Any source with unknown redistribution rights must use `redistribution: "link_only"`.
- A rule may not be marked `VALIDATED-SH` without a frozen validation record based on legally usable Shanghai formal-exam material.
- The reading order is a personal A/B decision; neither question-first nor passage-first is an official universal rule.
- Re-answering a seen item does not count as transfer; transfer requires a delayed, unseen passage.
- AI may search for counterexamples and audit logic but may not override official keys or human adjudication.
- Student-facing stable guidance must include applicability, non-applicability, a fallback action, and a visible evidence status.

---

## Planned File Map

| Path | Responsibility |
|---|---|
| `README.md` | Entry point, use order, trust model, and validation commands |
| `.gitignore` | Exclude private papers, audio, images, local attempts, and generated caches |
| `stumax_os/__init__.py` | Package marker and public validation version |
| `stumax_os/validation.py` | JSON loading, field validation, cross-reference checks, and maturity gates |
| `stumax_os/metrics.py` | Attempt-log metrics for correctness, time, confidence, and transfer |
| `scripts/validate_content.py` | Command-line validation entry point |
| `scripts/summarize_attempts.py` | Command-line learner feedback summary |
| `tests/test_validation.py` | Unit and repository-content tests for evidence integrity |
| `tests/test_metrics.py` | Unit tests for attempt metrics and grouping |
| `data/sources/sources.json` | Public source and license registry |
| `data/exams/2027.json` | Versioned exam structure with confirmed and unconfirmed fields |
| `data/rules/reading.json` | Reading rule registry and maturity state |
| `data/cases/reading.json` | Public case metadata and minimal analysis records |
| `private/materials/.gitkeep` | Documents the local-only source directory without committing materials |
| `docs/handbook/2027/00-exam-map.md` | Human-readable 2027 exam map |
| `docs/handbook/2027/reading/01-tagging-guide.md` | Reading demand and error taxonomy |
| `docs/handbook/2027/reading/02-sop-beginner.md` | Full beginner reading chapter |
| `docs/handbook/2027/reading/03-quick-card.md` | One-page execution card |
| `docs/handbook/2027/reading/04-training-loop.md` | Practice, feedback, spacing, and transfer protocol |
| `docs/validation/reading-corpus-readiness.md` | Corpus inventory rules and validation-release gate |
| `templates/reading-attempts.csv` | Ready-to-use learner attempt log |
| `CHANGELOG.md` | Versioned changes, withdrawals, and known limitations |

## Public Data Interfaces

### Source record

```json
{
  "id": "SHMEEA-SPRING-2026",
  "title": "2026年上海市普通高校春季考试招生实施办法",
  "publisher": "上海市教育考试院",
  "url": "https://www.shmeea.edu.cn/page/06300/20251118/19864.html",
  "published_at": "2025-11-18",
  "accessed_at": "2026-07-28",
  "source_tier": "A1",
  "exam_years": [2026],
  "paper_status": "policy_only",
  "answer_status": "none",
  "scoring_status": "official_structure",
  "license_status": "unknown",
  "redistribution": "link_only",
  "verification": "primary_source",
  "notes": "Confirms 115-point written and 35-point listening-speaking structure."
}
```

### Exam record

```json
{
  "exam_year": 2027,
  "target": "Shanghai autumn Gaokao English",
  "status": "PROVISIONAL_BASELINE",
  "baseline_year": 2026,
  "total_score": 150,
  "opportunities": 2,
  "score_selection": "higher_of_january_and_june",
  "written": {"score": 115, "minutes": 105},
  "listening_speaking": {"score": 35, "minutes": 35},
  "source_ids": ["SHEDU-GAOKAO-2026", "SHMEEA-SPRING-2026"],
  "confirmed_for_target_year": [],
  "requires_2027_confirmation": [
    "total_score",
    "opportunities",
    "written.score",
    "written.minutes",
    "listening_speaking.score",
    "listening_speaking.minutes",
    "internal_written_modules",
    "listening_speaking_tasks",
    "subjective_scoring_rubrics"
  ]
}
```

### Rule record

```json
{
  "id": "READ-EVIDENCE-001",
  "title": "用最小充分证据决定答案",
  "student_action": "找到支持答案所需的最小文本范围，再写出证据到选项之间的推理桥。",
  "status": "PROVISIONAL",
  "evidence_labels": ["RESEARCH-SUPPORTED", "OFFICIAL-OBSERVED"],
  "source_ids": ["MOE-HS-EN-2020", "SHMEEA-REVIEW-2026-SPRING"],
  "applies_when": ["需要判断事实、关系、推断、主旨、态度、词义或结构时"],
  "not_when": ["没有合法可核验题面或答案来源时，不用于宣称真题规律"],
  "fallback": "若无法找到充分证据，标记为低信心并回到题干对象、关系和限制条件。",
  "failure_modes": ["只找原词复现", "忽略跨句证据", "用常识补充文本没有提供的前提"],
  "known_example_ids": [],
  "counterexample_search": {
    "scope": "2021-2026 official reviews and available formal-paper metadata",
    "result": "No universal single-sentence-location claim is made; cross-sentence and cross-paragraph evidence remain allowed."
  },
  "validation_ids": [],
  "version": "2027.0.1"
}
```

### Case record

```json
{
  "id": "CASE-READ-2008-AUTUMN-001",
  "exam_year": 2008,
  "session": "autumn",
  "source_id": "SHMEEA-PAPER-2008-AUTUMN",
  "paper_status": "official_full_page",
  "answer_status": "official_page",
  "redistribution": "link_only",
  "passage_reference": "Official page image; full text is not mirrored.",
  "item_reference": "Not assigned because adjudication_status is UNANALYSED.",
  "question_demands": [],
  "evidence_note": "Public record remains unanalysed until the item image and official key are independently checked.",
  "rule_ids": [],
  "adjudication_status": "UNANALYSED",
  "notes": "Historical case for intake workflow testing, not evidence of 2027 format."
}
```

### Attempt-log columns

```text
attempt_id,attempted_at,student_id,paper_id,passage_id,item_id,mode,is_unseen,is_delayed,answer,key_status,is_correct,confidence_0_100,seconds,error_stage,rule_ids,evidence_note,next_action
```

---

### Task 1: Repository Validation Foundation

**Files:**
- Create: `.gitignore`
- Create: `stumax_os/__init__.py`
- Create: `stumax_os/validation.py`
- Create: `scripts/validate_content.py`
- Create: `tests/__init__.py`
- Create: `tests/test_validation.py`
- Create: `private/materials/.gitkeep`

**Interfaces:**
- Consumes: repository root as `pathlib.Path`.
- Produces: `validate_repository(root: Path) -> list[str]` and CLI exit code `0` for valid content, `1` for validation errors.

- [ ] **Step 1: Write failing tests for missing registries, duplicate IDs, unsafe redistribution, and valid minimal content**

```python
# tests/test_validation.py
import json
import tempfile
import unittest
from pathlib import Path

from stumax_os.validation import validate_repository


class RepositoryValidationTests(unittest.TestCase):
    def make_root(self, sources):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        (root / "data/sources").mkdir(parents=True)
        (root / "data/sources/sources.json").write_text(
            json.dumps(sources, ensure_ascii=False), encoding="utf-8"
        )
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


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the tests and confirm the import or function failure**

Run: `python3 -m unittest tests.test_validation -v`

Expected: FAIL because `stumax_os.validation` does not exist.

- [ ] **Step 3: Implement the source-registry validator**

```python
# stumax_os/validation.py
import json
from pathlib import Path
from typing import Any, Dict, List

SOURCE_FIELDS = {
    "id", "title", "publisher", "url", "published_at", "accessed_at",
    "source_tier", "exam_years", "paper_status", "answer_status",
    "scoring_status", "license_status", "redistribution", "verification", "notes"
}
SOURCE_TIERS = {"A1", "A2", "B", "C", "D", "E"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_repository(root: Path) -> List[str]:
    path = root / "data/sources/sources.json"
    if not path.exists():
        return ["missing data/sources/sources.json"]
    records = load_json(path)
    errors: List[str] = []
    seen = set()
    for record in records:
        source_id = record.get("id", "<missing-id>")
        missing = sorted(SOURCE_FIELDS - set(record))
        if missing:
            errors.append(f"{source_id}: missing fields: {', '.join(missing)}")
        if source_id in seen:
            errors.append(f"duplicate source id: {source_id}")
        seen.add(source_id)
        if record.get("source_tier") not in SOURCE_TIERS:
            errors.append(f"{source_id}: invalid source_tier")
        if record.get("license_status") == "unknown" and record.get("redistribution") != "link_only":
            errors.append(f"{source_id}: unknown license requires link_only")
    return errors
```

```python
# stumax_os/__init__.py
__version__ = "2027.0.1"
```

```python
# scripts/validate_content.py
#!/usr/bin/env python3
from pathlib import Path
from stumax_os.validation import validate_repository


def main() -> int:
    errors = validate_repository(Path.cwd())
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Content validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

```gitignore
# .gitignore
private/materials/*
!private/materials/.gitkeep
private/attempts/*
__pycache__/
*.pyc
.DS_Store
```

- [ ] **Step 4: Run the unit tests**

Run: `python3 -m unittest tests.test_validation -v`

Expected: 3 tests pass.

- [ ] **Step 5: Commit the validation foundation**

```bash
git add .gitignore stumax_os scripts tests private/materials/.gitkeep
git commit -m "feat: add evidence registry validation"
```

---

### Task 2: Official Source Registry and 2027 Exam Map

**Files:**
- Create: `data/sources/sources.json`
- Create: `data/exams/2027.json`
- Create: `docs/handbook/2027/00-exam-map.md`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Consumes: source IDs defined in `data/sources/sources.json`.
- Produces: validated `data/exams/2027.json`; `validate_exam_record(record: dict, source_ids: set[str]) -> list[str]`.

- [ ] **Step 1: Add failing tests for exam source references and provisional 2027 fields**

Extend the test helper and add these tests:

```python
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


def test_exam_rejects_unknown_source(self):
    exam = {
        "exam_year": 2027, "baseline_year": 2026, "status": "PROVISIONAL_BASELINE",
        "source_ids": ["UNKNOWN-SOURCE"], "requires_2027_confirmation": ["total_score"]
    }
    errors = validate_repository(self.make_root([], exam=exam))
    self.assertIn("exam 2027: unknown source id: UNKNOWN-SOURCE", errors)


def test_confirmed_exam_cannot_keep_unconfirmed_fields(self):
    exam = {
        "exam_year": 2027, "baseline_year": 2026, "status": "CONFIRMED",
        "source_ids": [], "requires_2027_confirmation": ["total_score"]
    }
    errors = validate_repository(self.make_root([], exam=exam))
    self.assertIn("exam 2027: confirmed status cannot retain unconfirmed fields", errors)
```

- [ ] **Step 2: Run the focused tests**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`

Expected: FAIL because exam validation has not been implemented.

- [ ] **Step 3: Extend validation for the exam record**

Implement:

```python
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
    return errors
```

Update `validate_repository` to load `data/exams/2027.json` when present and append these errors.

- [ ] **Step 4: Populate seven primary source records**

Create exact records for:

| ID | URL | Purpose |
|---|---|---|
| `MOE-HS-EN-2020` | `https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html` | National high-school English curriculum standard |
| `SHEDU-GAOKAO-2026` | `https://edu.sh.gov.cn/xxgk2_zdgz_rxgkyzs_04/20260421/b3b06847c5654c53a1167208210430a0.html` | 2026 Shanghai autumn Gaokao arrangements |
| `SHMEEA-SPRING-2026` | `https://www.shmeea.edu.cn/page/06300/20251118/19864.html` | 2026 spring-exam arrangements |
| `SHMEEA-REVIEW-2026-SPRING` | `https://www.shmeea.edu.cn/page/02300/20260104/19984.html` | Official 2026 spring written-paper review |
| `SHMEEA-REVIEW-2025-AUTUMN` | `https://www.shmeea.edu.cn/page/02200/20250609/19465.html` | Official 2025 autumn-paper review |
| `SHMEEA-SPEAKING-2026` | `https://www.shmeea.edu.cn/page/02300/20251208/19926.html` | Official 2026 listening-speaking simulation notice |
| `NCAC-COPYRIGHT-2021` | `https://www.ncac.gov.cn/xxfb/flfg/flfg_532/202103/t20210309_50530.html` | Copyright Law published by the National Copyright Administration |

Use the URLs and factual boundaries already verified in `docs/research/2026-07-28-official-sources.md` and `docs/research/2026-07-28-exam-corpus.md`. Set every record's `license_status` to `unknown` and `redistribution` to `link_only` unless the source page itself provides an explicit reusable license.

- [ ] **Step 5: Create the provisional 2027 exam JSON and human-readable exam map**

Use the exam-record interface in this plan. The Markdown page must contain these headings and status language:

```markdown
# 2027 上海高考英语考试地图

> 状态：临时基线。以下结构来自 2026 官方文件，不代表 2027 已确认。

## 已由 2026 官方文件确认的最近结构
## 2027 必须重新确认的项目
## 当前不能声称的内容
## 学生现在可以安全采用的准备原则
## 官方来源
```

The page must explicitly avoid publishing an internal written-module score table because the current official public evidence does not support one.

- [ ] **Step 6: Run content validation and unit tests**

Run: `python3 scripts/validate_content.py && python3 -m unittest -v`

Expected: `Content validation passed`; all tests pass.

- [ ] **Step 7: Commit the official baseline**

```bash
git add data/sources data/exams docs/handbook/2027/00-exam-map.md stumax_os/validation.py tests/test_validation.py
git commit -m "feat: add 2027 exam evidence baseline"
```

---

### Task 3: Reading Taxonomy and Rule Registry

**Files:**
- Create: `data/rules/reading.json`
- Create: `docs/handbook/2027/reading/01-tagging-guide.md`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Consumes: source IDs from Task 2.
- Produces: `validate_rule_records(records: list[dict], source_ids: set[str]) -> list[str]` and stable reading taxonomy IDs.

- [ ] **Step 1: Write failing maturity and wording tests**

Add the helper and tests below. `valid_rule` returns a complete baseline record so each test isolates one failure.

```python
def valid_rule(self, rule_id):
    return {
        "id": rule_id,
        "title": "测试规则",
        "student_action": "先核对证据，再决定答案。",
        "status": "PROVISIONAL",
        "evidence_labels": ["RESEARCH-SUPPORTED"],
        "source_ids": [],
        "applies_when": ["题目要求文本理解时"],
        "not_when": ["题面来源不可核验时"],
        "fallback": "降低信心并回到题干限制条件。",
        "failure_modes": ["忽略限制条件"],
        "known_example_ids": [],
        "counterexample_search": {"scope": "formal-paper metadata", "result": "No universal claim made."},
        "validation_ids": [],
        "version": "2027.0.1"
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
    self.assertIn("READ-TEST-002: student_action contains banned absolute wording: 一定", errors)


def test_rule_rejects_unknown_source(self):
    rule = self.valid_rule("READ-TEST-003")
    rule["source_ids"] = ["SOURCE-MISSING"]
    errors = validate_repository(self.make_root([], rules=[rule]))
    self.assertIn("READ-TEST-003: unknown source id: SOURCE-MISSING", errors)
```

The banned terms are `一定`, `永远`, `必选`, `绝不`, `三长一短`, and `选最长`.

- [ ] **Step 2: Run focused tests and confirm failure**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`

Expected: FAIL because rule validation does not exist.

- [ ] **Step 3: Implement rule validation**

```python
BANNED_RULE_WORDING = {"一定", "永远", "必选", "绝不", "三长一短", "选最长"}
RULE_STATUSES = {"DRAFT", "PROVISIONAL", "VALIDATED-SH", "PERSONALIZED", "DEPRECATED"}


def validate_rule_records(records: List[Dict[str, Any]], source_ids: set) -> List[str]:
    errors: List[str] = []
    seen = set()
    for record in records:
        rule_id = record.get("id", "<missing-id>")
        if rule_id in seen:
            errors.append(f"duplicate rule id: {rule_id}")
        seen.add(rule_id)
        if record.get("status") not in RULE_STATUSES:
            errors.append(f"{rule_id}: invalid status")
        if record.get("status") == "VALIDATED-SH" and not record.get("validation_ids"):
            errors.append(f"{rule_id}: VALIDATED-SH requires validation_ids")
        for term in BANNED_RULE_WORDING:
            if term in record.get("student_action", ""):
                errors.append(f"{rule_id}: student_action contains banned absolute wording: {term}")
        for source_id in record.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"{rule_id}: unknown source id: {source_id}")
        for field in ("applies_when", "not_when", "failure_modes"):
            if not record.get(field):
                errors.append(f"{rule_id}: {field} must not be empty")
        if not record.get("fallback"):
            errors.append(f"{rule_id}: fallback must not be empty")
    return errors
```

- [ ] **Step 4: Define the reading taxonomy**

The tagging guide must define, include, exclude, and exemplify each demand family:

- `FACT`: retrieve an explicitly stated proposition.
- `RELATION`: identify cause, contrast, comparison, sequence, concession, or condition.
- `INFERENCE`: derive a conclusion using only text-supported premises.
- `MAIN_IDEA`: select the proposition with sufficient whole-text coverage and specificity.
- `ATTITUDE`: align target, polarity, and strength of stance.
- `WORD_MEANING`: infer contextual meaning through syntax, collocation, reference, and discourse role.
- `STRUCTURE`: identify information organization, paragraph role, or cohesion.
- `TRANSFER`: apply information from the passage to a new but constrained situation.

Define error-stage IDs: `PROMPT`, `LOCATE`, `PARSE`, `INTEGRATE`, `INFER`, `COMPARE`, `EXECUTE`, and `TIME`.

- [ ] **Step 5: Add six provisional reading rules**

Create rule records for:

- `READ-PROMPT-001`: parse object, relation, and limiting words.
- `READ-EVIDENCE-001`: identify the minimum sufficient evidence span.
- `READ-BRIDGE-001`: state the bridge from evidence to answer.
- `READ-OPTION-001`: compare object, scope, causality, time, and stance strength.
- `READ-MAIN-001`: verify main idea by whole-text coverage and exclusivity.
- `READ-ORDER-001`: choose question-first or passage-first through personal timed A/B testing.

Set each status to `PROVISIONAL`; none may use `VALIDATED-SH`. Use the exact evidence limits from the design spec and research reports.

- [ ] **Step 6: Run validation and tests**

Run: `python3 scripts/validate_content.py && python3 -m unittest -v`

Expected: validation passes; all tests pass.

- [ ] **Step 7: Commit the reading model**

```bash
git add data/rules/reading.json docs/handbook/2027/reading/01-tagging-guide.md stumax_os/validation.py tests/test_validation.py
git commit -m "feat: define provisional reading rule model"
```

---

### Task 4: Beginner Reading Chapter and Quick Card

**Files:**
- Create: `docs/handbook/2027/reading/02-sop-beginner.md`
- Create: `docs/handbook/2027/reading/03-quick-card.md`
- Create: `README.md`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Consumes: the six rule IDs and taxonomy IDs from Task 3.
- Produces: student-facing Markdown in full and one-page forms.

- [ ] **Step 1: Add failing document-contract tests**

```python
def test_quick_card_references_all_core_rules(self):
    text = (PROJECT_ROOT / "docs/handbook/2027/reading/03-quick-card.md").read_text(encoding="utf-8")
    for rule_id in {
        "READ-PROMPT-001", "READ-EVIDENCE-001", "READ-BRIDGE-001",
        "READ-OPTION-001", "READ-MAIN-001", "READ-ORDER-001"
    }:
        self.assertIn(rule_id, text)


def test_beginner_chapter_discloses_provisional_status(self):
    text = (PROJECT_ROOT / "docs/handbook/2027/reading/02-sop-beginner.md").read_text(encoding="utf-8")
    self.assertIn("当前状态：PROVISIONAL", text)
    self.assertIn("这不是官方规定的唯一做题顺序", text)
```

- [ ] **Step 2: Run the document tests**

Run: `python3 -m unittest tests.test_validation -v`

Expected: FAIL because the handbook files do not exist.

- [ ] **Step 3: Author the beginner chapter**

Use this exact top-level structure:

```markdown
# 上海高考英语阅读理解 SOP（2027 试点版）

> 当前状态：PROVISIONAL。它是可立即试用的训练流程，但不是官方规定的唯一做题顺序，也尚未达到 VALIDATED-SH。

## 使用前先知道三件事
## 开始一篇文章前：选择阅读模式
## 第一步：读懂题目要你做什么
## 第二步：找最小充分证据
## 第三步：写出证据到答案的桥
## 第四步：逐项审查选项
## 第五步：证据不足时如何回退
## 七类常见任务
## 八个错误发生阶段
## 做完以后怎样复盘
## 哪些流行口诀不能使用
## 当前证据与已知限制
```

For every operational section, include: rule ID, trigger, action, stop condition, fallback, one safe example written by the project, and one misuse example. Do not reproduce a full copyrighted passage.

- [ ] **Step 4: Author the quick card**

Keep the card under 120 Chinese lines. Use four bands:

1. `开始前`：choose `题先` or `文先`; no universal default.
2. `每道题`：prompt -> evidence -> bridge -> option comparison.
3. `卡住时`：re-read object/relation/limits, lower confidence, mark and move on.
4. `交卷前`：recheck high-confidence answers that lack a quoted evidence location.

Every band must cite its rule IDs. The footer must say `规则状态：PROVISIONAL；目标版本：2027；基线年份：2026`.

- [ ] **Step 5: Create the repository README**

The README must give this use order:

1. Read `docs/handbook/2027/00-exam-map.md`.
2. Study `01-tagging-guide.md` and `02-sop-beginner.md`.
3. Use `03-quick-card.md` during untimed practice, then timed practice.
4. Log attempts with `templates/reading-attempts.csv` after Task 6.
5. Run `python3 scripts/validate_content.py` before trusting a changed version.

It must distinguish `PROVISIONAL`, `VALIDATED-SH`, and `PERSONALIZED` in plain Chinese.

- [ ] **Step 6: Run tests and inspect document length**

Run: `python3 -m unittest -v && wc -l docs/handbook/2027/reading/03-quick-card.md`

Expected: all tests pass; quick card is at most 120 lines.

- [ ] **Step 7: Commit the first usable handbook**

```bash
git add README.md docs/handbook/2027/reading tests/test_validation.py
git commit -m "docs: add beginner reading SOP and quick card"
```

---

### Task 5: Case Registry and Private Material Intake Gate

**Files:**
- Create: `data/cases/reading.json`
- Create: `docs/validation/reading-corpus-readiness.md`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Consumes: source IDs, rule IDs, and private file hashes.
- Produces: `validate_case_records(cases: list[dict], source_by_id: dict[str, dict], rule_ids: set[str]) -> list[str]`; a public metadata record cannot claim analysis without a checked key.

- [ ] **Step 1: Write failing tests for case provenance and adjudication**

Add this case helper and three focused tests:

```python
def valid_case(self, case_id, source_id):
    return {
        "id": case_id, "exam_year": 2008, "session": "autumn",
        "source_id": source_id, "paper_status": "official_full_page",
        "answer_status": "unknown", "redistribution": "link_only",
        "passage_reference": "Official page image; full text is not mirrored.",
        "item_reference": "Not assigned because adjudication_status is UNANALYSED.",
        "question_demands": [], "evidence_note": "No analysis claimed.",
        "rule_ids": [], "adjudication_status": "UNANALYSED",
        "notes": "Historical intake record."
    }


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
    self.assertIn("CASE-3: official answer status requires A1, A2, or B source evidence", errors)
```

Add this test helper next to `valid_rule`:

```python
def valid_source(self, source_id, source_tier):
    return {
        "id": source_id, "title": "Source", "publisher": "Publisher",
        "url": "https://example.com/source", "published_at": "2008-01-01",
        "accessed_at": "2026-07-28", "source_tier": source_tier,
        "exam_years": [2008], "paper_status": "official_full_page",
        "answer_status": "unknown", "scoring_status": "unknown",
        "license_status": "unknown", "redistribution": "link_only",
        "verification": "primary_source", "notes": "Test source"
    }
```

- [ ] **Step 2: Run the focused tests**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`

Expected: FAIL because case validation does not exist.

- [ ] **Step 3: Implement case validation**

```python
def validate_case_records(
    cases: List[Dict[str, Any]], source_by_id: Dict[str, Dict[str, Any]], rule_ids: set
) -> List[str]:
    errors: List[str] = []
    for case in cases:
        case_id = case.get("id", "<missing-id>")
        source_id = case.get("source_id")
        source = source_by_id.get(source_id)
        if source is None:
            errors.append(f"{case_id}: unknown source id: {source_id}")
            continue
        if case.get("adjudication_status") == "ANALYSED" and not case.get("question_demands"):
            errors.append(f"{case_id}: ANALYSED requires a non-empty question_demands")
        if case.get("answer_status") == "official_page" and source.get("source_tier") not in {"A1", "A2", "B"}:
            errors.append(f"{case_id}: official answer status requires A1, A2, or B source evidence")
        for rule_id in case.get("rule_ids", []):
            if rule_id not in rule_ids:
                errors.append(f"{case_id}: unknown rule id: {rule_id}")
    return errors
```

- [ ] **Step 4: Register historical official paper pages without overstating relevance**

Add source records for these official pages:

- `SHMEEA-PAPER-2006-AUTUMN`: `https://www.shmeea.edu.cn/page/02200/20061015/3992.html`
- `SHMEEA-PAPER-2008-AUTUMN`: `https://www.shmeea.edu.cn/page/02200/20090513/4012.html`

Add one `UNANALYSED` case record for the 2008 page using the case interface in this plan.

Do not fill `question_demands`, `rule_ids`, or a textual answer until the page image and answer are manually checked. Explicitly mark the record historical and unsuitable for proving 2027 format.

- [ ] **Step 5: Write the corpus-readiness gate**

The document must require:

- legal access and redistribution status recorded per paper;
- paper and answer provenance checked separately;
- duplicate or adapted passages grouped together;
- development, tuning, and frozen groups assigned by passage or full paper;
- sample and harm thresholds frozen before viewing validation results;
- formal-paper insufficiency caps all rules at `PROVISIONAL`;
- simulation papers remain pressure tests, not substitutes for formal papers.

Include a private intake procedure: place local materials in `private/materials/`, record a SHA-256 hash and provenance in a local non-committed manifest, and never commit the file or manifest.

- [ ] **Step 6: Run validation, tests, and Git-ignore check**

Run:

```bash
python3 scripts/validate_content.py
python3 -m unittest -v
touch private/materials/ignore-check.pdf
git status --short --ignored private/materials/
```

Expected: validation and tests pass; `ignore-check.pdf` appears with `!!` and `.gitkeep` remains tracked. Remove only the temporary `ignore-check.pdf` after confirming the result.

- [ ] **Step 7: Commit the case gate**

```bash
git add data/sources/sources.json data/cases/reading.json docs/validation/reading-corpus-readiness.md stumax_os/validation.py tests/test_validation.py
git commit -m "feat: add provenance-gated reading cases"
```

---

### Task 6: Attempt Log, Feedback Metrics, and Training Loop

**Files:**
- Create: `templates/reading-attempts.csv`
- Create: `stumax_os/metrics.py`
- Create: `scripts/summarize_attempts.py`
- Create: `tests/test_metrics.py`
- Create: `docs/handbook/2027/reading/04-training-loop.md`

**Interfaces:**
- Consumes: attempt CSV rows using the exact columns defined in this plan.
- Produces: `summarize_attempts(rows: list[dict[str, str]]) -> dict[str, Union[int, float]]` and a plain-text learner report.

- [ ] **Step 1: Write failing metrics tests**

```python
# tests/test_metrics.py
import unittest
from stumax_os.metrics import summarize_attempts


class AttemptMetricsTests(unittest.TestCase):
    def test_seen_items_do_not_count_as_transfer(self):
        rows = [
            {"is_correct": "1", "is_unseen": "0", "is_delayed": "1", "seconds": "60", "confidence_0_100": "90"},
            {"is_correct": "1", "is_unseen": "1", "is_delayed": "1", "seconds": "80", "confidence_0_100": "70"},
            {"is_correct": "0", "is_unseen": "1", "is_delayed": "1", "seconds": "100", "confidence_0_100": "90"}
        ]
        summary = summarize_attempts(rows)
        self.assertEqual(3, summary["attempts"])
        self.assertEqual(0.5, summary["delayed_unseen_accuracy"])
        self.assertEqual(0.5, summary["high_confidence_error_rate"])
        self.assertEqual(80.0, summary["median_seconds"])
```

- [ ] **Step 2: Run the metrics tests**

Run: `python3 -m unittest tests.test_metrics -v`

Expected: FAIL because `stumax_os.metrics` does not exist.

- [ ] **Step 3: Implement metrics**

```python
# stumax_os/metrics.py
from statistics import median
from typing import Dict, List, Union


def summarize_attempts(rows: List[Dict[str, str]]) -> Dict[str, Union[int, float]]:
    delayed_unseen = [r for r in rows if r["is_unseen"] == "1" and r["is_delayed"] == "1"]
    high_confidence = [r for r in rows if int(r["confidence_0_100"]) >= 80]
    return {
        "attempts": len(rows),
        "accuracy": sum(int(r["is_correct"]) for r in rows) / len(rows) if rows else 0.0,
        "delayed_unseen_accuracy": (
            sum(int(r["is_correct"]) for r in delayed_unseen) / len(delayed_unseen)
            if delayed_unseen else 0.0
        ),
        "high_confidence_error_rate": (
            sum(1 - int(r["is_correct"]) for r in high_confidence) / len(high_confidence)
            if high_confidence else 0.0
        ),
        "median_seconds": float(median(int(r["seconds"]) for r in rows)) if rows else 0.0,
    }
```

- [ ] **Step 4: Implement the CSV summary CLI**

```python
# scripts/summarize_attempts.py
#!/usr/bin/env python3
import csv
import sys
from pathlib import Path
from stumax_os.metrics import summarize_attempts


def main(path: str) -> int:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    summary = summarize_attempts(rows)
    for key in sorted(summary):
        print(f"{key}: {summary[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
```

- [ ] **Step 5: Create the attempt template and training-loop chapter**

The CSV contains the exact header from this plan and no sample student identity.

The training chapter must define this loop:

`首次限时作答 -> 记录信心与用时 -> 核对答案状态 -> 提取证据 -> 还原错误推理 -> 选择下一动作 -> 间隔后做未见题 -> 更新个人规则状态`

It must prioritize high-confidence errors, reject `粗心` as a final diagnosis, distinguish correction from transfer, and describe question-first versus passage-first A/B testing using matched full passages.

- [ ] **Step 6: Run metrics and full test suites**

Run: `python3 -m unittest -v && python3 scripts/summarize_attempts.py templates/reading-attempts.csv`

Expected: all tests pass; empty template reports zero attempts without crashing.

- [ ] **Step 7: Commit the feedback loop**

```bash
git add templates stumax_os/metrics.py scripts/summarize_attempts.py tests/test_metrics.py docs/handbook/2027/reading/04-training-loop.md
git commit -m "feat: add reading feedback and transfer metrics"
```

---

### Task 7: Release Audit and Pilot Handoff

**Files:**
- Create: `CHANGELOG.md`
- Modify: `README.md`
- Modify: `docs/handbook/2027/reading/02-sop-beginner.md`
- Modify: `docs/handbook/2027/reading/03-quick-card.md`
- Modify: `docs/validation/reading-corpus-readiness.md`

**Interfaces:**
- Consumes: all public registries, handbook pages, validation output, and test output.
- Produces: release label `2027.0.1-PROVISIONAL` and an explicit list of conditions required for `VALIDATED-SH`.

- [ ] **Step 1: Run the complete automated gate**

Run:

```bash
python3 scripts/validate_content.py
python3 -m unittest discover -s tests -v
git status --short
```

Expected: content validation passes; all tests pass; only intentional release-document edits are uncommitted.

- [ ] **Step 2: Perform the spec-coverage audit**

Check and record each item in the changelog release entry:

- official numbers link to source IDs;
- 2027 status is provisional and 2026 is clearly identified as baseline;
- six rules expose applicability, non-applicability, fallback, status, and sources;
- handbook and quick card contain the same rule IDs;
- no stable rule uses banned absolute wording;
- public cases do not mirror full copyrighted content;
- the private directory is ignored;
- attempt logging distinguishes seen correction from unseen delayed transfer;
- no rule is labeled `VALIDATED-SH` without a frozen validation record.

- [ ] **Step 3: Write the release entry**

Use this release header:

```markdown
# Changelog

## 2027.0.1-PROVISIONAL - 2026-07-28

### Available now
### Evidence status
### Known limitations
### Conditions for VALIDATED-SH
### Withdrawn or rejected heuristics
```

List question-first as a personal A/B choice, and list option-length, answer-position, original-word matching, main-idea-by-first-last-only, and absolute-word rejection as withdrawn universal heuristics.

- [ ] **Step 4: Re-run the full gate after release edits**

Run:

```bash
python3 scripts/validate_content.py
python3 -m unittest discover -s tests -v
rg -n "三长一短|选最长|绝对词.*必错|一定选|永远" README.md docs/handbook data/rules
```

Expected: validation and tests pass. Any search matches appear only in explicitly rejected-heuristic sections, never as instructions.

- [ ] **Step 5: Commit the provisional pilot release**

```bash
git add README.md CHANGELOG.md docs/handbook docs/validation
git commit -m "release: publish 2027 reading pilot"
```

- [ ] **Step 6: Verify the final repository state**

Run:

```bash
git status --short
git log --oneline --decorate -8
```

Expected: clean working tree and a visible commit for each independently reviewable task.

---

## Deferred Independent Plans

The following systems remain outside this plan and require separate specifications and implementation plans after the reading pilot is reviewed:

- grammar and vocabulary in discourse;
- cloze;
- summary writing;
- Chinese-to-English translation;
- situational writing;
- listening-speaking testing;
- full-paper timing and two-attempt strategy.

This separation prevents unvalidated reading assumptions from becoming a shared foundation for unrelated modules.
