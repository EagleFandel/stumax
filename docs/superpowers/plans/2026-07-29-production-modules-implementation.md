# Productive Skills Modules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver complete provisional operating systems for summary writing, Chinese-to-English translation, and situational writing, including transparent training rubrics and subjective-score logging.

**Architecture:** Each module follows the module-package contract from Design v2.0. A shared rubric registry separates project training dimensions from official scoring claims, while module-specific rules define planning, production, and checking actions.

**Tech Stack:** Python 3.9 standard library, JSON, Markdown, `unittest`, Git.

## Global Constraints

- No training rubric may be labeled official without a registered official scoring source.
- AI output is feedback, not the authoritative score or answer.
- Important subjective samples require calibrated human review; double rating is recommended and disagreement is retained.
- Summary adds no external facts; translation preserves meaning rather than word order; writing prioritizes task fulfillment over ornamental vocabulary.
- All rules remain `PROVISIONAL` unless frozen Shanghai validation exists.

---

### Task 1: Training Rubric Registry

**Files:**
- Create: `data/rubrics/rubrics.json`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:** `validate_rubric_records(records, source_ids, module_ids) -> list[str]`.

- [ ] Write failing tests for unknown module/source, `official: true` without an official scoring source, empty dimensions, duplicate IDs, missing disclaimer, and invalid score bounds.
- [ ] Run RED: `python3 -m unittest tests.test_validation.RepositoryValidationTests -v`.
- [ ] Implement validation and add three training rubrics: `RUBRIC-SUMMARY-TRAINING-001`, `RUBRIC-TRANSLATION-TRAINING-001`, `RUBRIC-WRITING-TRAINING-001`. Each has `official: false`, no official score conversion, dimension descriptors, double-review guidance, and a visible disclaimer.
- [ ] Run GREEN and commit: `feat: add subjective training rubrics`.

---

### Task 2: Summary Writing Module

**Files:**
- Create: `data/rules/summary.json`
- Create: `docs/handbook/2027/summary/01-map.md`
- Create: `docs/handbook/2027/summary/02-sop-beginner.md`
- Create: `docs/handbook/2027/summary/03-quick-card.md`
- Create: `docs/handbook/2027/summary/04-training-loop.md`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** Rules `SUM-TASK-001`, `SUM-PROPOSITION-001`, `SUM-RELATION-001`, `SUM-SELECT-001`, `SUM-COMPRESS-001`, `SUM-REBUILD-001`, `SUM-AUDIT-001`.

- [ ] Write failing tests for rule IDs, quick-card references, `PROVISIONAL` disclosure, training-rubric disclaimer, and map IDs `PURPOSE`, `PROPOSITION`, `RELATION`, `SELECTION`, `COMPRESSION`, `PARAPHRASE`, `FIDELITY`, `LENGTH`.
- [ ] Run RED.
- [ ] Author rules and map. Explicitly reject sentence-by-sentence deletion, copying long source strings, adding opinion, and thesaurus-only paraphrase.
- [ ] Author SOP with this flow: `确认任务 -> 段落命题 -> 合并关系 -> 选择必要信息 -> 脱离原句重建 -> 核对忠实/连贯/篇幅`.
- [ ] Author card and loop; use project-authored mini texts only. Mark module `AVAILABLE`.
- [ ] Run full tests and commit: `feat: add summary writing operating system`.

---

### Task 3: Chinese-to-English Translation Module

**Files:**
- Create: `data/rules/translation.json`
- Create: `docs/handbook/2027/translation/01-map.md`
- Create: `docs/handbook/2027/translation/02-sop-beginner.md`
- Create: `docs/handbook/2027/translation/03-quick-card.md`
- Create: `docs/handbook/2027/translation/04-training-loop.md`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** Rules `TRANS-MEANING-001`, `TRANS-CHUNK-001`, `TRANS-PREDICATE-001`, `TRANS-RELATION-001`, `TRANS-GENERATE-001`, `TRANS-BACKCHECK-001`, `TRANS-EDIT-001`.

- [ ] Write failing contract tests for rule IDs, map IDs `MEANING`, `CHUNK`, `PREDICATE`, `RELATION`, `STRUCTURE`, `COLLOCATION`, `REGISTER`, `BACKCHECK`, and rubric disclaimer.
- [ ] Run RED.
- [ ] Author rules/map. Every structure is a candidate selected after meaning analysis; word-for-word mapping and a single “standard answer” claim are prohibited.
- [ ] Author SOP: `拆信息块 -> 定主干谓语 -> 标逻辑 -> 选结构 -> 分块生成 -> 合并 -> 回译核义 -> 编辑`.
- [ ] Training loop stores at least two acceptable variants when meaning and usage are defensible, then tracks error stage on unseen Chinese prompts.
- [ ] Mark available, verify, commit: `feat: add translation operating system`.

---

### Task 4: Situational Writing Module

**Files:**
- Create: `data/rules/writing.json`
- Create: `docs/handbook/2027/writing/01-map.md`
- Create: `docs/handbook/2027/writing/02-sop-beginner.md`
- Create: `docs/handbook/2027/writing/03-quick-card.md`
- Create: `docs/handbook/2027/writing/04-training-loop.md`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** Rules `WRITE-TASK-001`, `WRITE-CONTENT-001`, `WRITE-READER-001`, `WRITE-STRUCTURE-001`, `WRITE-DRAFT-001`, `WRITE-COHESION-001`, `WRITE-EDIT-001`, `WRITE-AUDIT-001`.

- [ ] Write failing tests for the eight IDs, map IDs `TASK`, `READER`, `PURPOSE`, `CONTENT`, `ORGANIZATION`, `COHESION`, `LANGUAGE`, `REGISTER`, `REVISION`, and explicit rejection of universal templates.
- [ ] Run RED.
- [ ] Author rules/map and SOP: `拆任务 -> 建内容清单 -> 选语域 -> 组织功能段 -> 起草 -> 连贯检查 -> 语言编辑 -> 任务复核`.
- [ ] Quick card checks every prompt requirement before language polish. Training loop uses plan/draft/revision comparison and delayed new prompts.
- [ ] Mark available, verify, commit: `feat: add situational writing operating system`.

---

### Task 5: Subjective Feedback Report

**Files:**
- Create: `scripts/summarize_subjective.py`
- Create: `stumax_os/rubrics.py`
- Create: `tests/test_rubrics.py`
- Create: `templates/subjective-reviews.csv`
- Create: `docs/validation/subjective-scoring.md`

**Interfaces:** `summarize_reviews(rows) -> dict` with dimension averages, rater disagreement, unresolved samples, and no official-score conversion.

- [ ] Write failing tests for two-rater agreement/disagreement, missing rubric, out-of-range dimension score, and empty input.
- [ ] Run RED.
- [ ] Implement parser/summary and CLI. Header includes `review_id,attempt_id,module,rubric_id,rater_id,dimension,score,max_score,comment,adjudication_status`.
- [ ] Document calibration: shared anchor samples, blind independent rating, discrepancy threshold, adjudication, versioned rubric, and explicit non-official status.
- [ ] Run tests/empty CLI and commit: `feat: add subjective feedback reporting`.

---

### Task 6: Productive Skills Release Gate

**Files:**
- Modify: `README.md`
- Modify: `CHANGELOG.md`
- Modify: `docs/handbook/2027/01-system-map.md`

- [ ] Add tests requiring summary, translation, and writing `AVAILABLE`, all three README links, and no `official` rubric claims.
- [ ] Run content validation, all tests, unified empty log, subjective empty review, `git diff --check`.
- [ ] Publish `2027.0.3-PROVISIONAL`, listing the training-rubric boundary and remaining listening/full-paper work.
- [ ] Commit: `release: publish productive skills modules`.
