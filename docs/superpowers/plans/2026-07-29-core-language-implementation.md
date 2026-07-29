# Core and Language Modules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generalize the reading pilot into a validated eight-module content platform, add unified attempt analytics, and deliver usable language-use and cloze modules.

**Architecture:** Add a module registry that maps every module to one rule file and four handbook files. Generalize rule validation across `data/rules/*.json`, then add a strict CSV parser and grouped metrics before authoring language-use and cloze content against the shared contract.

**Tech Stack:** Python 3.9 standard library, JSON, CSV, Markdown, `unittest`, Git.

## Global Constraints

- Target exam is the 2027 Shanghai autumn Gaokao English exam.
- The 2026 structure remains a provisional baseline until 2027 official policy is published.
- New rules start as `PROVISIONAL`; no rule becomes `VALIDATED-SH` without a frozen Shanghai formal-exam validation record.
- Every student-facing rule includes applicability, non-applicability, fallback, failure modes, evidence status, and source IDs.
- Public content contains links, metadata, necessary short quotations, and original analysis only.
- Grammar and vocabulary decisions must end with sentence/discourse substitution; isolated mechanical rules are reference aids, not final decision rules.
- Cloze decisions must allow evidence at phrase, sentence, paragraph, and whole-text levels.
- Existing reading behavior and its public file paths remain backward compatible.

---

### Task 1: Module Registry and Generic Rule Validation

**Files:**
- Create: `data/modules/modules.json`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Produces: `validate_module_records(records, source_ids, root) -> list[str]`.
- Changes rule discovery from one hard-coded reading file to all rule files declared by modules.

- [ ] **Step 1: Write failing tests**

Add tests asserting: duplicate module IDs fail; unknown module source IDs fail; missing rule/handbook files fail; a rule whose `module_id` disagrees with its file fails; duplicate rule IDs across two files fail; all eight required module IDs must exist in repository content.

Use this minimal record helper:

```python
def valid_module(self, module_id):
    return {
        "id": module_id,
        "title": module_id,
        "status": "PROVISIONAL",
        "target_exam_year": 2027,
        "baseline_year": 2026,
        "officially_observed": False,
        "source_ids": [],
        "rule_file": f"data/rules/{module_id}.json",
        "handbook_files": [f"docs/handbook/2027/{module_id}/{name}" for name in (
            "01-map.md", "02-sop-beginner.md", "03-quick-card.md", "04-training-loop.md"
        )],
        "limitations": ["Test limitation"],
        "fallback": "Use the general evidence process."
    }
```

- [ ] **Step 2: Run RED**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`

Expected: new module tests fail because module validation and generic rule discovery do not exist.

- [ ] **Step 3: Implement registry validation**

Define `REQUIRED_MODULE_IDS = {"language-use", "cloze", "reading", "summary", "translation", "writing", "listening-speaking", "full-paper"}`. Validate unique IDs, statuses, source references, paths relative to root, non-empty limitations/fallback, and quick-card length no greater than 120 lines. Load each declared rule file exactly once, validate rules, require `module_id`, enforce globally unique rule IDs and module-specific prefixes.

For incomplete construction during Tasks 1-5, require all eight modules only when validating the actual repository root; temporary unit-test roots may supply an explicit partial registry and validate only their records.

- [ ] **Step 4: Populate module records**

Register all eight modules. Point missing future files to the exact paths in Design v2.0 and temporarily create no fake files; repository validation may not pass until the current plan's later tasks and subsequent plans complete. Add `completion_status: "PLANNED" | "AVAILABLE"` so missing files are allowed only for `PLANNED`; final release rejects any planned module.

Mark reading `AVAILABLE`, language-use/cloze `PLANNED`, and the five later modules `PLANNED`.

- [ ] **Step 5: Run focused tests and commit**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v && git diff --check`

Commit: `feat: add module registry and generic rule validation`

---

### Task 2: Unified Attempt Parser and Grouped Metrics

**Files:**
- Create: `templates/attempts.csv`
- Create: `stumax_os/attempts.py`
- Modify: `stumax_os/metrics.py`
- Create: `tests/test_attempts.py`
- Modify: `tests/test_metrics.py`
- Modify: `scripts/summarize_attempts.py`

**Interfaces:**
- `parse_attempt_rows(rows: list[dict[str, str]]) -> tuple[list[dict], list[str]]`
- `summarize_by_module(rows: list[dict]) -> dict[str, dict[str, int | float]]`

- [ ] **Step 1: Write failing parser tests**

Test a valid objective row, an empty required field, invalid `is_unseen`, confidence `101`, `score > max_score`, and a subjective row with blank `is_correct` but valid scores. Exact header:

```text
attempt_id,attempted_at,student_id,exam_year,module,material_id,item_id,mode,is_unseen,is_delayed,key_status,is_correct,score,max_score,confidence_0_100,seconds,error_stage,rule_ids,evidence_note,next_action
```

- [ ] **Step 2: Run RED**

Run: `python3 -m unittest tests.test_attempts -v`

Expected: import failure for `stumax_os.attempts`.

- [ ] **Step 3: Implement strict parsing**

Reject missing headers/values, duplicate `attempt_id`, booleans outside `0/1`, confidence outside `0..100`, negative seconds, score outside `0..max_score`, and rows with neither objective correctness nor a subjective score. Return normalized integers/floats without mutating source rows.

- [ ] **Step 4: Write and implement grouped metric tests**

Require per-module attempts, objective accuracy, score rate, delayed-unseen transfer rate, high-confidence error rate, median seconds, and `error_stage_counts`. Unknown/unscored rows must not enter score denominators and must emit data-quality warnings.

- [ ] **Step 5: Update CLI**

`scripts/summarize_attempts.py` parses the unified template, prints validation errors to stderr with exit 1, and prints a deterministic plain-text total plus module sections on success. Preserve support for the legacy reading template by detecting its header and using the existing summary path.

- [ ] **Step 6: Verify and commit**

Run: `python3 -m unittest tests.test_attempts tests.test_metrics -v && python3 scripts/summarize_attempts.py templates/attempts.csv`

Expected: tests pass and an empty template prints zero attempts without crashing.

Commit: `feat: add unified attempt analytics`

---

### Task 3: Language-Use Rule Model

**Files:**
- Create: `data/rules/language-use.json`
- Create: `docs/handbook/2027/language-use/01-map.md`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Produces rule IDs `LANG-FUNCTION-001`, `LANG-SKELETON-001`, `LANG-PREDICATE-001`, `LANG-NONFINITE-001`, `LANG-CLAUSE-001`, `LANG-LEXIS-001`, `LANG-COHESION-001`, `LANG-SUBSTITUTE-001`.

- [ ] **Step 1: Write failing repository-contract tests**

Assert exactly the eight required rule IDs exist, every rule has `module_id: "language-use"`, every status is `PROVISIONAL`, and the map contains these taxonomy IDs: `SLOT`, `SKELETON`, `PREDICATE`, `NONFINITE`, `CLAUSE`, `NOMINAL`, `LEXIS`, `COHESION`.

- [ ] **Step 2: Run RED**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`

- [ ] **Step 3: Author rules**

Each rule uses the common schema. Use `MOE-HS-EN-2020` for integrated language-knowledge claims, `SHMEEA-REVIEW-2025-AUTUMN` for observed grammar-in-discourse and vocabulary-in-context claims, and `SHMEEA-REVIEW-2026-SPRING` only where its published review directly supports the task description. No rule claims a single visible suffix or Chinese translation determines the answer. `LANG-SUBSTITUTE-001` is the final whole-sentence/paragraph verification rule.

- [ ] **Step 4: Author the map**

For all eight taxonomy IDs provide definition, includes, excludes, safe example, boundary example, and next diagnostic action. Include a compact grammar decision tree covering finite predicate, nonfinite form, clauses, nominal system, and discourse connection without pretending to enumerate every English exception.

- [ ] **Step 5: Set module `AVAILABLE`, validate, commit**

Run: `python3 scripts/validate_content.py && python3 -m unittest -v`

Commit: `feat: define language-use rule model`

---

### Task 4: Language-Use Student Handbook

**Files:**
- Create: `docs/handbook/2027/language-use/02-sop-beginner.md`
- Create: `docs/handbook/2027/language-use/03-quick-card.md`
- Create: `docs/handbook/2027/language-use/04-training-loop.md`
- Modify: `tests/test_validation.py`

**Interfaces:** Uses all eight `LANG-*` rules.

- [ ] **Step 1: Write failing document tests**

Require the SOP disclosure `当前状态：PROVISIONAL`, all eight rule IDs in SOP/card, operational markers `触发/动作/停止条件/回退/安全示例/误用示例`, quick-card line count `<= 120`, and training-loop phrases `闭卷检索`, `整句代入`, `未见语篇`.

- [ ] **Step 2: Run RED, then author documents**

The SOP top-level flow is:

```text
判断空格功能 -> 恢复句法骨架 -> 确定谓语/非谓语/从句 -> 生成语法或词汇候选 -> 检查句际关系 -> 整句整段代入 -> 记录错误阶段
```

Include dedicated beginner sections for verb systems, clauses, nominal systems, lexical choice, and cohesion. Examples are project-authored fragments, not copied exam passages.

- [ ] **Step 3: Verify and commit**

Run: `python3 scripts/validate_content.py && python3 -m unittest -v && wc -l docs/handbook/2027/language-use/03-quick-card.md`

Commit: `docs: add language-use handbook`

---

### Task 5: Cloze Module

**Files:**
- Create: `data/rules/cloze.json`
- Create: `docs/handbook/2027/cloze/01-map.md`
- Create: `docs/handbook/2027/cloze/02-sop-beginner.md`
- Create: `docs/handbook/2027/cloze/03-quick-card.md`
- Create: `docs/handbook/2027/cloze/04-training-loop.md`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** Rule IDs `CLOZE-FRAME-001`, `CLOZE-LOCAL-001`, `CLOZE-RELATION-001`, `CLOZE-CHAIN-001`, `CLOZE-STANCE-001`, `CLOZE-OPTION-001`, `CLOZE-REREAD-001`.

- [ ] **Step 1: Write failing module tests**

Require the seven IDs, statuses, rule references in the quick card, taxonomy IDs `SYNTAX`, `COLLOCATION`, `REFERENCE`, `LOGIC`, `EVENT_CHAIN`, `SEMANTIC_FIELD`, `STANCE`, and `GLOBAL_COHERENCE`, plus the full-text reread rule.

- [ ] **Step 2: Run RED, author rules and map**

Rules explicitly reject fixed-collocation-only decisions, one-sentence-only decisions, emotional-polarity guessing, and “most common word” guessing. Each rule has local and global fallback.

- [ ] **Step 3: Author SOP, card, and loop**

Flow:

```text
不看选项建立段意 -> 判断空格句法功能 -> 检查局部搭配 -> 对齐句际逻辑 -> 保持事件链/语义场/立场 -> 比较选项 -> 全文回读
```

Training requires preserving first choices, marking evidence level, and testing on unseen passages.

- [ ] **Step 4: Mark module available, verify, commit**

Run: `python3 scripts/validate_content.py && python3 -m unittest -v && wc -l docs/handbook/2027/cloze/03-quick-card.md`

Commit: `feat: add cloze operating system`

---

### Task 6: Core and Language Release Gate

**Files:**
- Modify: `README.md`
- Modify: `CHANGELOG.md`
- Create: `docs/handbook/2027/01-system-map.md`

- [ ] **Step 1: Write repository completeness tests**

Require reading, language-use, and cloze `AVAILABLE`; later modules remain visibly `PLANNED`; README links all available modules; system map distinguishes available from planned.

- [ ] **Step 2: Run full gate**

Run:

```bash
python3 scripts/validate_content.py
python3 -m unittest discover -s tests -v
python3 scripts/summarize_attempts.py templates/attempts.csv
git diff --check
```

- [ ] **Step 3: Update release documentation and commit**

Publish interim label `2027.0.2-PROVISIONAL`, list exact available/planned modules and known limitations.

Commit: `release: publish core language modules`
