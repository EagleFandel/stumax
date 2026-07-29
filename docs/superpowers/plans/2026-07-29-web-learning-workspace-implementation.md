# Stumax Web Learning Workspace Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the complete responsive, static-first Stumax learning workspace from the existing Markdown, JSON, CSV, and Python contracts, with local practice data, Chinese search, offline reading, and evidence-safe feedback.

**Architecture:** Astro renders every public reading, rule, source, research, and index route at build time from a typed content catalog. Small framework-free browser modules use Dexie for local-only records and Papa Parse for versioned CSV interchange; JavaScript metrics are compared against Python on shared golden fixtures. Pagefind runs after static rendering, Workbox runs after Pagefind, and artifact/E2E gates reject authority drift, broken routes, privacy leaks, inaccessible interaction, or incomplete offline assets.

**Tech Stack:** Node 24, npm, Astro 7.1.5, strict TypeScript 6.0.3, Zod 4.4.3, Pagefind 1.5.2, Dexie 4.4.4, Papa Parse 5.5.4, Workbox Build 7.4.1, Vitest 4.1.10, Playwright 1.62.0, axe-core 4.12.1.

## Global Constraints

- Preserve the public release identifier exactly as `2027.1.0-PROVISIONAL`.
- The target exam is 2027 Shanghai autumn Gaokao English; all currently numeric institutional facts remain a 2026 provisional baseline until a registered 2027 source confirms them.
- Markdown, JSON, CSV templates, and Python remain canonical. The web UI must not maintain duplicate handbook prose, rule actions, source metadata, error-stage taxonomies, or metrics.
- Keep content completeness, rule maturity, evidence type, and answer authority as separate dimensions. `AVAILABLE` must render as `内容可用`, never as `VALIDATED-SH` or a certification check.
- `unknown` answers never enter correctness or score denominators. `third_party` results remain practice-only. Project rubrics remain `training_only` and never convert to official scores.
- First responses are immutable. Revisions are new records, never overwrites.
- No account, backend, cloud sync, telemetry, AI adjudication, predicted score, invented mastery percentage, ranking, streak, or gamification.
- Never copy, cache, index, or redistribute full `link_only`, license-unknown, private, or third-party source bodies.
- All public handbook content must remain readable without JavaScript. JavaScript enhances search, drawers, local records, review, and updates only.
- Visual implementation must match `DESIGN.md`: Noto Serif SC explanations, Noto Sans SC actions/UI, monospace IDs, `17px / 1.82` reading body, `42rem` maximum article width, L1 desktop, M1 mobile, C1 palette, no dark mode.
- Use base-aware URLs with `SITE_BASE_PATH`; build both `/` and `/stumax-test/` contracts with directory output and trailing slashes.
- Production service worker registration is disabled in development. A waiting worker cannot activate while any tab reports a dirty form.
- Node engines are `>=24.15.0 <25`; npm engines are `>=11 <12`; commit `package-lock.json`.

---

## Phase A: Canonical Contracts And Foundation

### Task 1: Move Error Stages Into Canonical JSON

**Files:**
- Create: `data/taxonomies/error-stages.json`
- Create: `stumax_os/taxonomies.py`
- Modify: `stumax_os/validation.py`
- Modify: `tests/test_validation.py`

**Interfaces:**
- Produces: `load_error_stage_ids(path: Optional[Path] = None) -> Dict[str, Set[str]]`
- Produces: JSON records shaped as `{ "module_id": string, "stages": [{ "id": string, "label": string }] }`
- Consumed later by: the Python validator and `src/lib/content/catalog.ts`

- [ ] **Step 1: Write failing taxonomy tests**

Add tests that assert all eight module IDs and the existing stage IDs are loaded, duplicate stage IDs fail, and `validate_rule_records()` rejects a stage removed from a temporary taxonomy. Labels are neutral student-facing names such as `PROMPT: 题干理解`, not new diagnostic claims.

- [ ] **Step 2: Run the focused tests and confirm RED**

Run: `python3 -m unittest tests.test_validation.RepositoryValidationTests.test_error_stage_taxonomy_is_canonical -v`

Expected: FAIL because `data/taxonomies/error-stages.json` and `load_error_stage_ids` do not exist.

- [ ] **Step 3: Add the JSON registry and loader**

Move the exact sets currently in `RULE_ERROR_STAGE_IDS` into JSON. Implement the loader with duplicate module/stage checks and make `validation.py` import the resulting map instead of embedding a second taxonomy.

```python
def load_error_stage_ids(path: Optional[Path] = None) -> Dict[str, Set[str]]:
    source = path or Path(__file__).parents[1] / "data/taxonomies/error-stages.json"
    records = json.loads(source.read_text(encoding="utf-8"))
    result: Dict[str, Set[str]] = {}
    for record in records:
        module_id = record["module_id"]
        stage_ids = [stage["id"] for stage in record["stages"]]
        if module_id in result or len(stage_ids) != len(set(stage_ids)):
            raise ValueError(f"duplicate taxonomy entry: {module_id}")
        result[module_id] = set(stage_ids)
    return result
```

- [ ] **Step 4: Run focused and full Python gates**

Run: `python3 -m unittest tests.test_validation -v && python3 scripts/validate_content.py`

Expected: all validation tests pass and `Content validation passed`.

- [ ] **Step 5: Commit**

```bash
git add data/taxonomies/error-stages.json stumax_os/taxonomies.py stumax_os/validation.py tests/test_validation.py
git commit -m "refactor: publish canonical error-stage taxonomy"
```

### Task 2: Version Attempts And Preserve First Responses

**Files:**
- Modify: `templates/attempts.csv`
- Create: `templates/attempt-revisions.csv`
- Modify: `stumax_os/attempts.py`
- Create: `stumax_os/revisions.py`
- Modify: `scripts/summarize_attempts.py`
- Modify: `tests/test_attempts.py`
- Create: `tests/test_revisions.py`
- Create: `tests/fixtures/web-contracts/attempts-v1.csv`
- Create: `tests/fixtures/web-contracts/reading-attempts-v1.csv`
- Create: `tests/fixtures/web-contracts/attempts-v2.csv`

**Interfaces:**
- Produces: `ATTEMPT_SCHEMA_VERSION = "2"`
- Produces: `upgrade_attempt_row(source: Dict[str, str]) -> Dict[str, str]`
- Produces: `parse_attempt_rows(rows) -> (normalized, errors)` accepting v1 and v2 input
- Produces: `parse_revision_rows(rows, attempt_ids) -> (normalized, errors)`

- [ ] **Step 1: Write failing v1/v2 and immutability-contract tests**

Tests must cover: new column order; `recorded` requires non-empty `first_response`; `blank` and `not_captured` require an empty response; v1 generic rows migrate to `not_captured`; legacy reading `answer` migrates to `recorded`; unknown keys remain unscored; revisions require an existing attempt and unique revision ID.

- [ ] **Step 2: Confirm RED**

Run: `python3 -m unittest tests.test_attempts tests.test_revisions -v`

Expected: FAIL on missing v2 fields and `stumax_os.revisions`.

- [ ] **Step 3: Implement the canonical v2 order and migration**

Use this exact leading order, followed by the existing scoring/evidence columns:

```python
ATTEMPT_COLUMNS = [
    "schema_version", "attempt_id", "attempted_at", "student_id",
    "exam_year", "module", "material_id", "item_id", "mode",
    "is_unseen", "is_delayed", "response_status", "response_kind",
    "first_response", "key_status", "is_correct", "score", "max_score",
    "confidence_0_100", "seconds", "error_stage", "rule_ids",
    "evidence_note", "next_action",
]
```

Allowed values are exactly:

```python
RESPONSE_STATUSES = {"recorded", "blank", "not_captured"}
RESPONSE_KINDS = {"choice", "short_text", "long_text", "transcript", "none"}
```

Do not expose an update API for normalized attempts. Corrections are revision rows with columns `revision_id,attempt_id,revised_at,revision_type,revised_response,feedback_authority,note`.

- [ ] **Step 4: Update blank templates and CLI ingestion**

`templates/attempts.csv` contains only the v2 header. The CLI detects v1/v2 from headers, upgrades in memory, and retains a warning for `not_captured` legacy responses without treating it as a parse error.

- [ ] **Step 5: Run focused and regression tests**

Run: `python3 -m unittest tests.test_attempts tests.test_revisions tests.test_metrics -v`

Expected: all focused tests pass.

- [ ] **Step 6: Commit**

```bash
git add templates stumax_os/attempts.py stumax_os/revisions.py scripts/summarize_attempts.py tests
git commit -m "feat: version immutable first-attempt records"
```

### Task 3: Add Budget Validation And Metric Denominators

**Files:**
- Create: `stumax_os/budgets.py`
- Modify: `stumax_os/metrics.py`
- Create: `scripts/web_contract_snapshot.py`
- Create: `tests/test_budgets.py`
- Modify: `tests/test_metrics.py`
- Create: `tests/fixtures/web-contracts/full-paper-budgets.csv`
- Create: `tests/fixtures/web-contracts/subjective-reviews.csv`
- Create: `tests/fixtures/web-contracts/expected-contract.json`

**Interfaces:**
- Produces: `parse_budget_rows(rows) -> (normalized, errors)`
- Produces: metric fields paired with explicit denominator counts
- Produces: `python3 scripts/web_contract_snapshot.py <fixture-dir>` JSON oracle

- [ ] **Step 1: Write failing parser and denominator tests**

Cover missing headers, negative seconds/counts, completed greater than attempted, partial score pairs, score outside bounds, duplicate profile IDs, empty denominators, official/human versus third-party separation, delayed unseen, high-confidence threshold `>=80`, even/odd medians, and unresolved subjective reviews.

- [ ] **Step 2: Confirm RED**

Run: `python3 -m unittest tests.test_budgets tests.test_metrics -v`

Expected: FAIL on missing budget parser and denominator count fields.

- [ ] **Step 3: Implement validation and counts**

Keep existing numeric values backward compatible, but add counts including `objective_attempts`, `validation_eligible_objective_attempts`, `third_party_objective_attempts`, `delayed_unseen_attempts`, `validation_eligible_delayed_unseen_attempts`, and `high_confidence_attempts`. A zero numeric value with a zero count means “no data”, not `0%`.

- [ ] **Step 4: Create one Python contract snapshot**

The snapshot script must parse the shared fixtures through production Python functions and emit sorted JSON. Do not hand-code metric values in JavaScript later; parity tests invoke this script.

- [ ] **Step 5: Run all Python gates**

Run: `python3 -m compileall -q stumax_os scripts tests && python3 scripts/validate_content.py && python3 scripts/audit_release.py && python3 -m unittest discover -s tests -v`

Expected: all tests pass with release still `2027.1.0-PROVISIONAL`.

- [ ] **Step 6: Commit**

```bash
git add stumax_os scripts tests
git commit -m "feat: publish browser metric contract fixtures"
```

### Task 4: Scaffold The Strict Astro Workspace

**Files:**
- Create: `.nvmrc`
- Create: `package.json`
- Create: `package-lock.json`
- Create: `astro.config.mjs`
- Create: `tsconfig.json`
- Create: `vitest.config.ts`
- Create: `playwright.config.ts`
- Create: `.prettierrc.json`
- Create: `src/env.d.ts`
- Create: `src/lib/site.ts`
- Create: `src/pages/index.astro`
- Create: `web-tests/unit/smoke.test.ts`

**Interfaces:**
- Produces npm commands: `dev`, `check`, `test:unit`, `test:contracts`, `build`, `test:artifacts`, `test:e2e`, `verify`
- Produces `import.meta.env.BASE_URL` as the only browser base-path input

- [ ] **Step 1: Write a failing workspace smoke test**

The test imports `src/lib/site.ts` and expects `withBase('/2027/')` to return `/2027/` for `/` and `/stumax-test/2027/` for `/stumax-test/`.

- [ ] **Step 2: Create the exact package manifest and install**

Use exact versions from the approved research baseline:

```json
{
  "name": "stumax",
  "private": true,
  "type": "module",
  "engines": {"node": ">=24.15.0 <25", "npm": ">=11 <12"},
  "scripts": {
    "dev": "astro dev",
    "preview": "astro preview",
    "check": "astro check && tsc --noEmit",
    "format:check": "prettier --check .",
    "test:unit": "vitest run web-tests/unit --passWithNoTests",
    "test:contracts": "vitest run web-tests/contracts --passWithNoTests",
    "test:artifacts": "vitest run web-tests/artifacts --passWithNoTests",
    "test:e2e": "playwright test",
    "build": "astro build",
    "verify": "npm run check && npm run test:unit && npm run test:contracts && npm run build && npm run test:artifacts && npm run test:e2e"
  },
  "dependencies": {
    "@fontsource-variable/noto-sans-sc": "5.3.0",
    "@fontsource-variable/noto-serif-sc": "5.3.0",
    "dexie": "4.4.4",
    "github-slugger": "2.0.0",
    "lucide-astro": "0.556.0",
    "papaparse": "5.5.4",
    "unist-util-visit": "5.1.0",
    "zod": "4.4.3"
  },
  "devDependencies": {
    "@astrojs/check": "0.9.10",
    "@axe-core/playwright": "4.12.1",
    "@playwright/test": "1.62.0",
    "@types/node": "26.1.2",
    "@types/papaparse": "5.5.2",
    "astro": "7.1.5",
    "fake-indexeddb": "6.2.5",
    "jsdom": "30.0.1",
    "pagefind": "1.5.2",
    "prettier": "3.9.6",
    "prettier-plugin-astro": "0.14.1",
    "typescript": "6.0.3",
    "vitest": "4.1.10",
    "workbox-build": "7.4.1"
  }
}
```

Run: `npm install`

Expected: lockfile created with no peer-resolution failure.

- [ ] **Step 3: Configure static directory output**

`astro.config.mjs` must set `output: 'static'`, `trailingSlash: 'always'`, `build.format: 'directory'`, and normalized `base: process.env.SITE_BASE_PATH || '/'`. Development must not register a service worker.

- [ ] **Step 4: Implement the minimum `withBase` helper and page**

The root page must be static, set `lang="zh-CN"`, show the exact release/version boundary from `data/release.json`, and contain no marketing hero or fabricated personal state.

- [ ] **Step 5: Run scaffold gates**

Run: `npm run check && npm run test:unit && npm run build`

Expected: Astro check, one unit test, and static build pass.

- [ ] **Step 6: Commit**

```bash
git add .nvmrc package.json package-lock.json astro.config.mjs tsconfig.json vitest.config.ts playwright.config.ts .prettierrc.json src web-tests
git commit -m "build: scaffold strict Astro workspace"
```

---

## Phase B: Content, Reading, Evidence, And Search

### Task 5: Build The Typed Content Catalog And Route Rewriter

**Files:**
- Create: `src/content.config.ts`
- Create: `src/lib/content/schemas.ts`
- Create: `src/lib/content/json-array-loader.ts`
- Create: `src/lib/content/routes.ts`
- Create: `src/lib/content/anchors.ts`
- Create: `src/lib/content/remark-route-links.ts`
- Create: `src/lib/content/catalog.ts`
- Create: `web-tests/contracts/content-catalog.test.ts`
- Create: `web-tests/contracts/route-rewrite.test.ts`

**Interfaces:**
- Produces: `getContentCatalog(): Promise<ContentCatalog>`
- Produces: `publicRouteForSourcePath(sourcePath: string): string`
- Produces: `rewriteContentHref(fromSourcePath: string, href: string): string`
- Produces: `routeForRule(id)` and `routeForSource(id)`

- [ ] **Step 1: Write failing catalog coverage tests**

Assert exactly 38 handbook entries, 8 modules, 59 rules, 34 sources, 3 rubrics, unique IDs, valid foreign keys, and the explicit root/module route map. Include the 54 current `.md`/`.csv` links and anchor cases. Assert reading uses its declared `01-tagging-guide.md`, not a guessed filename.

- [ ] **Step 2: Confirm RED**

Run: `npm run test:contracts -- content-catalog route-rewrite`

Expected: FAIL because catalog and rewrite modules do not exist.

- [ ] **Step 3: Implement Content Layer collections and array expansion**

Use `glob()` for `docs/handbook/2027/**/*.md` and `docs/research/*.md`. The JSON array loader reads original files in place, calls `parseData`, and stores one entry per stable record ID. Zod schemas must express every current required field and reject missing evidence, source, and route relations.

- [ ] **Step 4: Implement the single route manifest**

Encode the approved mappings for six root handbook files, four views per module from `handbook_files`, research slugs, rule/source routes, and `/downloads/templates/:filename`. Normalize source paths to repository-relative POSIX paths.

- [ ] **Step 5: Implement deterministic links and anchors**

Use `github-slugger` for heading slugs. Prefix headings only on merged plan/exam pages (`daily-weekly--`, `twelve-week--`, `exam-map--`, `exam-day--`). The remark plugin receives `file.path`, resolves relative targets, rewrites public links through the manifest, and throws on unknown files or anchors.

- [ ] **Step 6: Run catalog, content, and type gates**

Run: `npm run test:contracts -- content-catalog route-rewrite && npm run check && python3 scripts/validate_content.py`

Expected: all pass.

- [ ] **Step 7: Commit**

```bash
git add src/content.config.ts src/lib/content web-tests/contracts
git commit -m "feat: add typed content and route catalog"
```

### Task 6: Implement The Approved Reading Shell And Static Routes

**Files:**
- Create: `src/styles/tokens.css`
- Create: `src/styles/global.css`
- Create: `src/styles/print.css`
- Create: `src/layouts/WorkspaceLayout.astro`
- Create: `src/layouts/ArticleLayout.astro`
- Create: `src/components/TrustStrip.astro`
- Create: `src/components/DesktopShelf.astro`
- Create: `src/components/MobileContextBar.astro`
- Create: `src/components/MobileBottomNav.astro`
- Create: `src/components/ArticleToc.astro`
- Create: `src/components/EvidenceRail.astro`
- Create: `src/components/StatusLabel.astro`
- Create: `src/components/HandbookSection.astro`
- Create: `src/pages/2027/index.astro`
- Create: `src/pages/2027/modules/index.astro`
- Create: `src/pages/2027/modules/[module]/index.astro`
- Create: `src/pages/2027/modules/[module]/[view].astro`
- Create: `src/pages/2027/plan/index.astro`
- Create: `src/pages/2027/exam/index.astro`
- Create: `src/pages/about/version/index.astro`
- Create: `web-tests/contracts/static-routes.test.ts`

**Interfaces:**
- Consumes: `ContentCatalog`, `DESIGN.md` tokens, `withBase()`
- Produces: no-JS-readable routes and shared semantic layouts

- [ ] **Step 1: Write failing static-route assertions**

Build-fixture tests assert the trust strip appears on deep links, 32 module handbook views render canonical Markdown, merged pages expose their prefixed anchors, module navigation always has map/SOP/quick/training, and every page retains source status and fallback text.

- [ ] **Step 2: Confirm RED**

Run: `npm run test:contracts -- static-routes`

Expected: FAIL because layouts/routes are absent.

- [ ] **Step 3: Implement design tokens and font loading**

Import only the approved Noto Serif/Sans SC variable packages. Define every color from `DESIGN.md`, fixed font sizes, `letter-spacing: 0`, 4px spacing scale, 44px controls, visible `:focus-visible`, and reduced-motion rules. Explanatory Markdown uses serif; navigation, SOP actions, forms, and controls use sans; IDs use monospace fallback.

- [ ] **Step 4: Implement L1 desktop and M1 mobile layouts**

At wide desktop render 14rem shelf + max-42rem article + 15rem context rail below a full-width trust strip. Collapse the right rail first, then left navigation. At mobile render context top bar, one article column with 16px padding, and safe-area-aware bottom navigation. Use Lucide Astro icons only for familiar icon commands, with accessible labels/tooltips.

- [ ] **Step 5: Render the handbook without card fragmentation**

Use continuous article flow, semantic headings, skip link, landmarks, stable anchors, current-route indicators, and print-preserved version/status/rule IDs/fallbacks. Quick pages stay concise because they consume current quick-card Markdown rather than duplicate text.

- [ ] **Step 6: Run build, artifact, and no-JS checks**

Run: `npm run check && npm run build && npm run test:contracts -- static-routes`

Expected: all routes build and static HTML contains article content before any client script runs.

- [ ] **Step 7: Commit**

```bash
git add src/styles src/layouts src/components src/pages web-tests/contracts/static-routes.test.ts
git commit -m "feat: render responsive editorial handbook"
```

### Task 7: Add Rule, Source, Research, Evidence, And Search Surfaces

**Files:**
- Create: `src/components/RuleContract.astro`
- Create: `src/components/EvidenceDimensions.astro`
- Create: `src/components/SourceSummary.astro`
- Create: `src/components/SearchDialog.astro`
- Create: `src/lib/search/client.ts`
- Create: `src/pages/2027/rules/[ruleId].astro`
- Create: `src/pages/2027/evidence/index.astro`
- Create: `src/pages/sources/[sourceId].astro`
- Create: `src/pages/research/index.astro`
- Create: `src/pages/research/[slug].astro`
- Create: `scripts/build-search.mjs`
- Create: `scripts/build-web.mjs`
- Create: `scripts/audit-web-output.mjs`
- Modify: `package.json`
- Create: `web-tests/contracts/evidence-rendering.test.ts`
- Create: `web-tests/artifacts/output-audit.test.ts`
- Create: `web-tests/artifacts/search-index.test.ts`

**Interfaces:**
- Consumes: typed catalog only; never imports raw JSON in a component
- Produces: 59 rule routes, 34 source routes, research routes, Pagefind index, output audit

- [ ] **Step 1: Write failing evidence and search contracts**

Assert all rule fields render; `内容可用`, maturity, evidence labels, and answer authority are separate; source pages show metadata plus outbound link only; `link_only` source text is absent; output audit catches missing routes/anchors/templates/private strings; search queries cover `最小充分证据`, `停损`, `非官方评分`, `READ-EVIDENCE-001`, and a source ID.

- [ ] **Step 2: Confirm RED**

Run: `npm run test:contracts -- evidence-rendering && npm run build && npm run test:artifacts`

Expected: FAIL on absent evidence routes/search index.

- [ ] **Step 3: Implement permanent evidence pages and progressive disclosure**

Render applies, does-not-apply, fallback, failure modes, evidence basis, source classifications, counterexample search, validation IDs, and version. Contextual evidence uses a `<details>` or enhanced drawer whose full-page link remains visible without JavaScript. External links use `rel="noopener noreferrer external"` and never enter Pagefind body or runtime cache.

- [ ] **Step 4: Build and theme Pagefind**

Run Pagefind only after Astro output. Index `data-pagefind-body` content plus explicit type/year/status metadata; mark navigation, trust repetition, evidence rails, and forms ignored. Implement a keyboard-accessible custom dialog over Pagefind's browser API with Chinese UI and a static evidence/module index fallback.

Update `npm run build` to call `node scripts/build-web.mjs`. The orchestrator runs Python content validation and release audit, Astro build, output-link audit, Pagefind, then the Pagefind/search audit in that exact order. Task 11 appends Workbox generation after these steps.

- [ ] **Step 5: Add strict output audit**

Parse generated HTML structurally. Assert route/anchor/download reachability, counts, `lang=zh-CN`, deep-link trust strip, no `/private/`, no personal fixture values, no restricted full text, and no unbased root asset URLs under `/stumax-test/`.

Also gzip every non-search first-load JavaScript asset and fail when the route's initial total exceeds 100 KiB. Report Pagefind, fonts, and later PWA assets as separate size categories so the evidence text is never removed merely to improve a score.

- [ ] **Step 6: Run root and subpath builds**

Run: `npm run build && npm run test:artifacts && SITE_BASE_PATH=/stumax-test/ npm run build && npm run test:artifacts`

Expected: both build modes and Chinese search contracts pass.

- [ ] **Step 7: Commit**

```bash
git add src/components src/lib/search src/pages scripts web-tests/artifacts web-tests/contracts
git commit -m "feat: add evidence-safe search and source routes"
```

---

## Phase C: Local Practice And Review

### Task 8: Implement Dexie Schema, Migrations, Tombstones, And Backup

**Files:**
- Create: `src/lib/local/types.ts`
- Create: `src/lib/local/schemas.ts`
- Create: `src/lib/local/db.ts`
- Create: `src/lib/local/migrations.ts`
- Create: `src/lib/local/backup.ts`
- Create: `src/lib/local/repository.ts`
- Create: `web-tests/unit/local-db.test.ts`
- Create: `web-tests/unit/local-backup.test.ts`

**Interfaces:**
- Produces: stable database `stumax-learning-workspace`
- Produces: `createAttempt`, `addRevision`, `softDeleteAttempt`, `restoreAttempt`
- Produces: `exportBackup()` and atomic `restoreBackup(mode)`

- [ ] **Step 1: Write failing IndexedDB tests with `fake-indexeddb`**

Cover all v1 tables/indexes, immutable attempt creation, revision foreign keys, tombstone restore, transaction rollback, duplicate import batch IDs, v1-to-v2 Dexie fixture upgrade, backup SHA-256 verification, merge conflict abort, replace confirmation token, migration failure preserving the old store, and `versionchange` closing behavior.

- [ ] **Step 2: Confirm RED**

Run: `npm run test:unit -- local-db local-backup`

Expected: FAIL because local modules do not exist.

- [ ] **Step 3: Implement Zod domain types and Dexie tables**

Use the exact keys/indexes from spec section 10. `attempts.put()` must not be part of the public repository API. A duplicate `attemptId` returns a typed conflict. Revisions/reviews validate their parent and module inside the same transaction.

- [ ] **Step 4: Implement versioned backup and recovery**

Serialize sorted arrays with `{format:'stumax-local-backup', schemaVersion, contentVersion, exportedAt, tables, sha256}`. Validate the envelope before opening a write transaction. `merge` aborts the whole restore on any collision; `replace-local-database` requires an exact confirmation value and only clears personal tables after validation succeeds.

- [ ] **Step 5: Implement blocked/versionchange coordination**

Close stale connections on accepted `versionchange`; otherwise switch the page to read-only and expose export/retry. Do not clear or auto-upgrade by creating another database name.

- [ ] **Step 6: Run focused gates**

Run: `npm run test:unit -- local-db local-backup && npm run check`

Expected: all pass.

- [ ] **Step 7: Commit**

```bash
git add src/lib/local web-tests/unit
git commit -m "feat: add recoverable local learning database"
```

### Task 9: Implement CSV Preview, Atomic Import, Export, And Metric Parity

**Files:**
- Create: `src/lib/local/csv.ts`
- Create: `src/lib/local/imports.ts`
- Create: `src/lib/local/metrics.ts`
- Create: `src/lib/local/python-parity.ts`
- Create: `web-tests/unit/csv.test.ts`
- Create: `web-tests/contracts/metric-parity.test.ts`
- Copy as test inputs: `tests/fixtures/web-contracts/*`

**Interfaces:**
- Produces: `previewCsv(kind, text): ImportPreview`
- Produces: `commitImport(preview, duplicatePolicy): Promise<ImportResult>`
- Produces: `exportCsv(kind, rows): string`
- Produces: `summarizeByModule(rows)` matching Python output

- [ ] **Step 1: Write failing CSV and parity tests**

Use real Papa Parse input for BOM, commas, quotes, CRLF, embedded newlines, empty fields, duplicate IDs, v1/v2 attempts, legacy reading answers, unknown scoring rejection, third-party separation, formula-leading cells (`=`, `+`, `-`, `@`), subjective reviews, budgets, empty data, and median behavior.

- [ ] **Step 2: Confirm RED**

Run: `npm run test:unit -- csv && npm run test:contracts -- metric-parity`

Expected: FAIL because CSV/metric modules do not exist.

- [ ] **Step 3: Implement structured preview and all-or-nothing commit**

Preview returns normalized valid rows, per-line warnings/errors, detected schema, and a digest. No write occurs during preview. Commit rechecks the digest and runs one Dexie transaction. Attempt duplicates allow only `abort`, `skip`, or `new-id`; replacement is not an option.

- [ ] **Step 4: Implement safe exact-order exports**

Use canonical template order, UTF-8 BOM for spreadsheet compatibility, empty strings for nulls, and apostrophe-prefix any cell beginning with a formula character. Strip internal fields such as `importBatchId` and `deletedAt`.

- [ ] **Step 5: Compare JavaScript to production Python**

The Vitest contract invokes `python3 scripts/web_contract_snapshot.py tests/fixtures/web-contracts`, normalizes JSON key order, and compares JavaScript field-for-field. If Python execution fails or values diverge, the test and UI metric availability fail closed.

- [ ] **Step 6: Run focused and Python gates**

Run: `npm run test:unit -- csv && npm run test:contracts -- metric-parity && python3 -m unittest discover -s tests -v`

Expected: all pass.

- [ ] **Step 7: Commit**

```bash
git add src/lib/local web-tests tests/fixtures scripts/web_contract_snapshot.py
git commit -m "feat: enforce CSV and metric parity"
```

### Task 10: Build Attempt-Led Diagnostic, Practice, And Weekly Review

**Files:**
- Create: `src/features/diagnostic/DiagnosticWorkspace.astro`
- Create: `src/features/practice/AttemptForm.astro`
- Create: `src/features/practice/RevisionForm.astro`
- Create: `src/features/practice/SubjectiveReviewForm.astro`
- Create: `src/features/practice/BudgetForm.astro`
- Create: `src/features/practice/ImportWorkspace.astro`
- Create: `src/features/practice/BackupControls.astro`
- Create: `src/features/review/WeeklyReview.astro`
- Create: `src/features/home/HomeWorkspace.astro`
- Create: `src/features/reading/ReadingPositionTracker.astro`
- Create: `src/components/FormStatus.astro`
- Modify: `src/pages/index.astro`
- Modify: `src/pages/2027/index.astro`
- Modify: `src/pages/2027/modules/[module]/[view].astro`
- Create: `src/pages/2027/start/index.astro`
- Create: `src/pages/2027/practice/index.astro`
- Create: `src/pages/2027/review/index.astro`
- Create: `web-tests/e2e/diagnostic.spec.ts`
- Create: `web-tests/e2e/practice.spec.ts`
- Create: `web-tests/e2e/review.spec.ts`

**Interfaces:**
- Consumes: catalog, local repository, CSV preview/import, parity-checked metrics
- Produces: complete local-only user journeys and accessible form states

- [ ] **Step 1: Write failing user-journey tests**

Cover: zero data produces only “收集一份合格首次记录”; no error-stage selection without `sourceAttemptId`; first attempt becomes immutable; `unknown` disables correctness/score; `third_party` displays practice-only notice; revision preserves first response; subjective ratings retain raw disagreements and always say `training_only`; budgets reject impossible counts/scores; import errors preview before commit; delete is recoverable; clear requires validated backup or explicit confirmation; review with denominator zero says `暂无可计算记录`; `n<5` shows `x / n`, not a percentage; homepage restores the current personal action without inventing progress; reading position restores a route/heading but is never called mastery; IndexedDB denial and quota errors retain form content and expose CSV/CLI/backup recovery.

- [ ] **Step 2: Confirm RED in Chromium**

Run: `npm run build && npx playwright test web-tests/e2e/diagnostic.spec.ts web-tests/e2e/practice.spec.ts web-tests/e2e/review.spec.ts --project=chromium`

Expected: FAIL because interactive pages are absent.

- [ ] **Step 3: Implement the attempt-led diagnostic**

Render the canonical diagnostic Markdown first. The enhancement collects module/material/year/key identity, saves a first attempt, then unlocks taxonomy stage selection. Candidate actions come only from rules linked to that stage; the user edits/confirms one and withdrawal conditions. Save it as `PERSONALIZED`, never as a public rule update.

- [ ] **Step 4: Implement practice and recovery forms**

Group visible labels by material/source, first response, answer authority, confidence/time, evidence/error stage, and next action. Use clear controls, persistent labels, live-region errors, dirty-form tracking, transactional import, standard CSV download, full JSON backup, tombstone restore, and explicit destructive confirmation.

Subjective review uses the canonical rubric ID/version/dimensions, keeps both raters and unresolved disagreement visible, and labels AI input only as `第二意见`. Full-paper budgets use the new Python-equivalent validator and remain personal measured budgets, never official timing advice. Storage quota or IndexedDB unavailability switches interactions to a non-destructive read-only/recovery state while the static handbook stays usable.

- [ ] **Step 5: Implement evidence-safe weekly review**

Show raw record/data-quality counts, validation-eligible and third-party results separately, unknown count, delayed unseen, high-confidence errors, median seconds, stage distribution, and unresolved subjective disagreements. Never display `0%` for empty denominators. Do not auto-generate an action; require the user to select evidence, stage, linked rule action, and withdrawal conditions.

The home workspace shows the permanent trust strip, current single personal action or the zero-data diagnostic entry, withdrawal conditions, local data/last-backup status, and current version boundary. The reading tracker saves only `{route, headingId, updatedAt}` after a real heading intersection and labels it `阅读位置` everywhere.

- [ ] **Step 6: Run focused E2E and accessibility checks**

Run: `npm run build && npx playwright test web-tests/e2e/diagnostic.spec.ts web-tests/e2e/practice.spec.ts web-tests/e2e/review.spec.ts --project=chromium`

Expected: all journeys pass.

- [ ] **Step 7: Commit**

```bash
git add src/features src/components/FormStatus.astro src/pages/2027 web-tests/e2e
git commit -m "feat: add local diagnostic and review workspace"
```

---

## Phase D: Offline, Release Gates, And Delivery

### Task 11: Add Production-Only Offline And Safe Updates

**Files:**
- Create: `public/manifest.webmanifest`
- Create: `public/icons/stumax-192.png`
- Create: `public/icons/stumax-512.png`
- Create: `src/components/UpdateNotice.astro`
- Create: `src/lib/pwa/register.ts`
- Create: `src/lib/pwa/dirty-state.ts`
- Create: `scripts/generate-sw.mjs`
- Create: `scripts/audit-precache.mjs`
- Modify: `scripts/build-web.mjs`
- Modify: `package.json`
- Create: `web-tests/contracts/pwa-config.test.ts`
- Create: `web-tests/e2e/offline.spec.ts`
- Create: `web-tests/e2e/update.spec.ts`

**Interfaces:**
- Produces: generated `dist/sw.js` after Pagefind
- Produces: cross-tab dirty-form state and explicit waiting-worker activation

- [ ] **Step 1: Write failing PWA contract tests**

Assert no service-worker registration in `astro dev`; production output includes manifest and registration; generated config has `skipWaiting:false`, `clientsClaim:false`, `cleanupOutdatedCaches:true`, 8 MiB limit, and base-aware scope; precache includes every public HTML page, Pagefind JS/WASM/index fragment, local font, icon, and template download; external source URLs are absent.

- [ ] **Step 2: Confirm RED**

Run: `npm run build && npm run test:contracts -- pwa-config`

Expected: FAIL because PWA files and generated worker are absent.

- [ ] **Step 3: Generate approved bitmap app icons and manifest**

Create restrained C1 ink-green/cool-white PNG marks at exact 192 and 512 dimensions; no gradients, fake seals, certification marks, or text too small to render. The manifest uses `display: standalone`, `lang: zh-CN`, base-aware `start_url`, and theme/background colors from `DESIGN.md`.

- [ ] **Step 4: Generate and audit the worker after Pagefind**

Call `workbox-build.generateSW()` with `globDirectory:'dist'`, explicit glob patterns, `maximumFileSizeToCacheInBytes: 8 * 1024 * 1024`, `skipWaiting:false`, `clientsClaim:false`, `cleanupOutdatedCaches:true`, and no third-party runtime route. Parse Workbox output and fail if a required same-origin artifact is missing.

- [ ] **Step 5: Implement safe activation**

Register only in production. Coordinate dirty state through `BroadcastChannel('stumax-update-state')` with `storage` fallback. A waiting worker receives `SKIP_WAITING` only after all tabs report clean and the user selects `安全更新`; reload only on `controllerchange`. An unavailable IndexedDB or migration failure keeps the site readable and exposes backup/retry.

- [ ] **Step 6: Run offline and update E2E**

Run: `npm run build && npx playwright test web-tests/e2e/offline.spec.ts web-tests/e2e/update.spec.ts --project=chromium`

Expected: first install, offline restart/search/records, waiting update, dirty-form deferral, and safe activation pass.

- [ ] **Step 7: Commit**

```bash
git add public src/components/UpdateNotice.astro src/lib/pwa scripts web-tests
git commit -m "feat: add safe offline reading and updates"
```

### Task 12: Complete Browser Matrix, Visual, Print, Privacy, And CI Gates

**Files:**
- Modify: `playwright.config.ts`
- Create: `web-tests/e2e/navigation.spec.ts`
- Create: `web-tests/e2e/search.spec.ts`
- Create: `web-tests/e2e/accessibility.spec.ts`
- Create: `web-tests/e2e/responsive.spec.ts`
- Create: `web-tests/e2e/print.spec.ts`
- Create: `web-tests/e2e/no-js.spec.ts`
- Create: `web-tests/e2e/privacy.spec.ts`
- Create: `web-tests/e2e/subpath.spec.ts`
- Create: `scripts/report-build-size.mjs`
- Create: `data/web-build-baseline.json`
- Create: `docs/deployment/static-host-checklist.md`
- Create: `.github/workflows/ci.yml`
- Modify: `README.md`
- Modify: `CHANGELOG.md`

**Interfaces:**
- Produces: release command `npm run verify`
- Produces: local run command `npm run dev -- --host 127.0.0.1`

- [ ] **Step 1: Write the remaining failing release journeys**

Cover all route-manifest links/anchors, rule -> evidence -> source, quick -> fallback -> full explanation, Chinese search, no-JS public navigation, keyboard drawers/focus return, axe on representative pages, 200% zoom, reduced motion, print preservation, 1440x900/1024x768/390x844/360x800 screenshots, root/subpath assets, and absence of `private`, fixture personal data, and restricted source bodies.

Also cover 2026/2027 labels beside every exam number, module overview separation of `内容可用`/maturity/limitations, tablet rail-to-drawer collapse, search-unavailable static fallback, safe rendering of repository Markdown without executable script tags, storage quota recovery, backup reminder, and outbound source links remaining network-only while offline.

- [ ] **Step 2: Confirm RED on at least one missing gate**

Run: `npm run build && npx playwright test web-tests/e2e --project=chromium`

Expected: at least the newly added matrix/audit test fails before its supporting configuration or fix is added.

- [ ] **Step 3: Configure Chromium, Firefox, And WebKit**

Run core reading, navigation, form, CSV, and IndexedDB journeys on all three. Run service-worker update tests where browser support is stable and keep the underlying config/manifest contract browser-independent. Configure named viewport projects for the four approved screenshot sizes.

- [ ] **Step 4: Fix only evidence-backed release failures**

For every failure, add or retain the smallest reproducing test, make the implementation match `DESIGN.md` and the spec, and rerun the focused journey. Do not loosen assertions to hide status, overflow, focus, offline, or content-boundary defects.

- [ ] **Step 5: Add CI and operating documentation**

CI runs Python compile/content/release/tests, `npm ci`, `npm run check`, unit/contracts, root and subpath production builds, artifact/precache audits, and Playwright. README documents Node/npm prerequisites, `npm ci`, dev/build/verify commands, local-only data, backup responsibility, no-JS behavior, and the non-official provisional boundary. CHANGELOG records the web workspace without changing the public release identifier.

Run `node scripts/report-build-size.mjs --write-baseline data/web-build-baseline.json` on the accepted production build and commit the exact byte counts by category. Subsequent release verification fails above 10% growth unless CHANGELOG contains a same-version size explanation. The static-host checklist requires the eventual host to verify CSP, HSTS, `nosniff`, referrer policy, service-worker scope/cache headers, directory deep links, and correct MIME types; generic local output must not claim those headers are active.

- [ ] **Step 6: Run the full release gate fresh**

Run:

```bash
python3 -m compileall -q stumax_os scripts tests
python3 scripts/validate_content.py
python3 scripts/audit_release.py
python3 -m unittest discover -s tests -v
npm ci
npm run check
npm run test:unit
npm run test:contracts
npm run build
npm run test:artifacts
SITE_BASE_PATH=/stumax-test/ npm run build
npm run test:artifacts
npm run build
npm run test:e2e
git diff --check
git status --short
```

Expected: every command exits 0; all browser projects pass; no unexpected generated or personal file is tracked.

- [ ] **Step 7: Commit**

```bash
git add playwright.config.ts web-tests .github/workflows/ci.yml README.md CHANGELOG.md
git commit -m "test: gate complete web learning workspace"
```

## Final Review And Delivery

- [ ] Generate a whole-branch review package from the design-baseline commit to `HEAD` and dispatch an independent spec/code reviewer.
- [ ] Fix every Critical and Important finding with a reproducing test, then re-run focused and full gates.
- [ ] Run the `design-review` skill against real desktop/mobile screenshots and remove visual inconsistencies without changing the approved direction.
- [ ] Run the `e2e-full-testing` release gate and record scope, evidence, findings, and release verdict.
- [ ] Start the final local development server on a free port, verify the actual URL with Playwright, and give the user the URL plus repository/file links.
