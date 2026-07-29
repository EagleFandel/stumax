# Listening, Full-Paper, and Complete System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver listening-speaking and full-paper operating systems, complete the student learning path, and publish the eight-module `2027.1.0-PROVISIONAL` system.

**Architecture:** Separate stable listening/speaking abilities from year-specific task profiles, and make full-paper timing a personal measured budget rather than an unsupported official module table. Finish with a release auditor that rejects missing modules, hidden provisional status, broken references, and public private-material leakage.

**Tech Stack:** Python 3.9 standard library, JSON, Markdown, CSV, `unittest`, Git.

## Global Constraints

- 2025+ listening-speaking materials never share a task-profile version with pre-2025 structures.
- Gated official simulations are referenced but not scraped, bypassed, mirrored, or treated as formal scores.
- No internal written-module score table is called official without a registered primary source.
- Timing and module order are personal measured defaults, not universal Shanghai rules.
- Two-exam strategy uses the official higher-score policy but makes no unsupported relative-difficulty prediction.
- Final release requires all eight modules `AVAILABLE`, all rules `PROVISIONAL` or better with valid evidence gates, and a clean repository.

---

### Task 1: Listening-Speaking Task Profiles and Module

**Files:**
- Create: `data/task-profiles/listening-speaking.json`
- Create: `data/rules/listening-speaking.json`
- Create: `docs/handbook/2027/listening-speaking/01-map.md`
- Create: `docs/handbook/2027/listening-speaking/02-sop-beginner.md`
- Create: `docs/handbook/2027/listening-speaking/03-quick-card.md`
- Create: `docs/handbook/2027/listening-speaking/04-training-loop.md`
- Create: `docs/validation/listening-speaking-materials.md`
- Modify: `stumax_os/validation.py`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** `validate_task_profiles(records, source_ids) -> list[str]`; rules `LS-PREVIEW-001`, `LS-LISTEN-001`, `LS-NOTE-001`, `LS-RECOVER-001`, `LS-PLAN-001`, `LS-DELIVER-001`, `LS-REVIEW-001`, `LS-DEVICE-001`.

- [ ] Write failing tests: profile version/source required; pre-2025 and post-2025 structures cannot share an ID; simulation grades cannot be `formal_score`; closed/gated assets must be `link_only`; eight rule IDs and quick-card references required.
- [ ] Run RED.
- [ ] Register `SH-2025PLUS-ABILITY-BASELINE` with stable abilities and unknown task fields; do not invent task counts or scoring. Register pre-2025 only as historical/incompatible.
- [ ] Author map IDs `PREVIEW`, `GIST`, `DETAIL`, `RELATION`, `NOTE`, `MEMORY`, `PRONUNCIATION`, `CONTENT`, `FLUENCY`, `REPAIR`, `DEVICE`.
- [ ] Author SOP/card/loop with separate listening and speaking branches, replay/no-replay training modes, self-recording, intelligibility review, and device/environment rehearsal. No formal score prediction.
- [ ] Mark available, validate, commit: `feat: add listening-speaking operating system`.

---

### Task 2: Full-Paper Timing and Two-Opportunity Module

**Files:**
- Create: `data/rules/full-paper.json`
- Create: `docs/handbook/2027/full-paper/01-map.md`
- Create: `docs/handbook/2027/full-paper/02-sop-beginner.md`
- Create: `docs/handbook/2027/full-paper/03-quick-card.md`
- Create: `docs/handbook/2027/full-paper/04-training-loop.md`
- Create: `templates/full-paper-budget.csv`
- Modify: `data/modules/modules.json`
- Modify: `tests/test_validation.py`

**Interfaces:** Rules `PAPER-VERSION-001`, `PAPER-BASELINE-001`, `PAPER-BUDGET-001`, `PAPER-ORDER-001`, `PAPER-STOPLOSS-001`, `PAPER-CHECK-001`, `PAPER-REVIEW-001`, `PAPER-TWO-CHANCE-001`.

- [ ] Write failing tests for rule IDs, exact official source references on two-opportunity claims, quick-card references, and absence of unsupported internal module scores.
- [ ] Run RED.
- [ ] Author map IDs `VERSION`, `BASELINE`, `BUDGET`, `ORDER`, `STOPLOSS`, `COMPLETION`, `CHECK`, `RECOVERY`, `SECOND_ATTEMPT`.
- [ ] Author SOP: verify version -> load personal budget -> execute module order -> apply per-item stop loss -> preserve completion -> evidence-based check -> post-paper review -> next-opportunity decision.
- [ ] CSV header: `profile_id,exam_year,module,planned_seconds,actual_seconds,items_attempted,items_completed,score,max_score,confidence_note,next_adjustment`; provide blank template only.
- [ ] Mark available, validate, commit: `feat: add full-paper operating system`.

---

### Task 3: Complete Student Navigation and Study Cycle

**Files:**
- Create: `docs/handbook/2027/02-diagnostic-start.md`
- Create: `docs/handbook/2027/03-daily-weekly-cycle.md`
- Create: `docs/handbook/2027/04-twelve-week-path.md`
- Create: `docs/handbook/2027/05-exam-day.md`
- Modify: `docs/handbook/2027/01-system-map.md`
- Modify: `README.md`
- Modify: `tests/test_validation.py`

- [ ] Write failing tests requiring links to all eight modules, diagnostic/logging instructions, daily/weekly/12-week paths, exam-day fallback, and visible `PROVISIONAL` status.
- [ ] Run RED.
- [ ] Author diagnostic start that chooses one primary error stage and never predicts a score from one paper.
- [ ] Author daily/weekly cycle using retrieval, spacing, unseen transfer, high-confidence-error priority, and one personal-rule change per week.
- [ ] Author 12-week path as phases with adjustable workload, not a claim of universal optimal duration. Every phase has entry/exit checks and recovery for missed weeks.
- [ ] Author exam-day card that uses only confirmed total timing and personal module budgets; unknown 2027 details trigger the exam-map fallback.
- [ ] Verify and commit: `docs: add complete student learning path`.

---

### Task 4: Release Auditor

**Files:**
- Create: `stumax_os/release.py`
- Create: `scripts/audit_release.py`
- Create: `tests/test_release.py`
- Create: `data/release.json`
- Modify: `scripts/validate_content.py`

**Interfaces:** `audit_release(root: Path, expected_version: str) -> list[str]`.

- [ ] Write failing tests for planned module, missing handbook link, stale release version, quick card over 120 lines, public material file extension under `private/materials`, banned wording used as instruction, and valid minimal release.
- [ ] Run RED.
- [ ] Implement audit and integrate it into content validation only when `data/release.json` exists.
- [ ] Add `data/release.json` with version, target year, baseline year, eight module IDs, required commands, known external blockers, and `status: PROVISIONAL`.
- [ ] Run focused/full tests and commit: `feat: add complete-system release audit`.

---

### Task 5: Final Full-System Publication

**Files:**
- Modify: `README.md`
- Modify: `CHANGELOG.md`
- Modify: `data/release.json`
- Modify: all module quick cards only if audit finds inconsistent footer/version language

- [ ] Confirm all eight module records are `AVAILABLE`, every rule file validates, every handbook file exists, and every quick card is at most 120 lines.
- [ ] Confirm source/copyright boundaries, training-rubric disclaimers, listening profile limitations, and no `VALIDATED-SH` without validation IDs.
- [ ] Run fresh full gate:

```bash
python3 -m compileall -q stumax_os scripts tests
python3 scripts/validate_content.py
python3 scripts/audit_release.py
python3 -m unittest discover -s tests -v
python3 scripts/summarize_attempts.py templates/attempts.csv
python3 scripts/summarize_subjective.py templates/subjective-reviews.csv
git diff --check
git status --short
```

- [ ] Publish `2027.1.0-PROVISIONAL` with exact available features, known external blockers, rejected heuristics, and `VALIDATED-SH` conditions.
- [ ] Commit: `release: publish complete 2027 English OS`.

---

### Task 6: Whole-Repository Review and Local Integration

- [ ] Generate a review package from the pre-system base to release HEAD.
- [ ] Review plan coverage, content provenance, Python behavior, test quality, student usability, and unsupported official claims.
- [ ] Fix every Critical/Important finding and re-review.
- [ ] Re-run the complete publication gate on the merged `main` branch.
- [ ] Remove the owned worktree and merged feature branch only after merged verification passes.
