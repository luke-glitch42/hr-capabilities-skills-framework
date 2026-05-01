# HR Capabilities & Skills Framework — Phase 1.0 POC Spec

> **Status:** Draft, pending user review then Codex adversarial review (dual at spec gate per Standard tier)
> **Author:** Claude Code (drafted 2026-04-30)
> **Tier:** Standard (per `docs/rubrics/review-protocol.md` §12)
> **Intake-prompt:** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md`
> **Working file (live build):** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/working-CLAUDE.md` (created at build start)

---

## 1. Purpose

Produce a complete, reviewer-validated mapping of all 98 APQC Process Classification Framework (PCF) Level-4 activities under the "Develop and Manage Human Capital" tab to relevant Lightcast HR skills. The mapping is captured in a diff-able schema with a documented rubric and exported as an .xlsx for non-technical colleague review. The pipeline is HR-first with **documented extension seams**: adding a second function (finance, IT, etc.) in a future phase requires new input CSVs, a `functions.yaml` entry, and any per-function script work explicitly enumerated in §8 — no architectural changes to the core schemas, rubric model, or pipeline shape, but per-function code edits at named seams are expected for source-schema variations.

This is the proof-of-concept phase for a multi-function capabilities & skills framework that will eventually back client-facing organizational and operating-model design services with AI-optimization analysis.

---

## 2. Goals & Non-goals

### Goals
1. **Ingest** the two source .xlsx files (Lightcast Skills Framework, APQC PCF) into clean, filtered CSVs (one-time per function).
2. **Propose mappings** via an LLM agent using a defined rubric — for each of the 98 APQC HCM activities, generate up to N candidate Lightcast HR skills (default `N=5`, configurable via CLI flag) with rubric scores and rationale.
3. **Review mappings** via human-in-the-loop workflow — accept, reject, or edit each proposed mapping; rationale required for accepted/rejected.
4. **Export** the final accepted mappings as a multi-tab .xlsx workbook structured for non-technical colleague review.
5. **Validate** outputs against schema, coverage targets, and rubric completeness.
6. **Document** the rubric, pipeline, and modularity hooks so a future agent can extend the framework to a new function with no design rework.

### Non-goals (explicitly deferred)
- Mapping any non-HR function (Phase 2.0+)
- AI-augmentability scoring as a rubric dimension (Phase 2.x — separate analysis pass after base mapping is stable)
- Confidence scoring as a separate rubric dimension (revisit after POC if Centrality alone proves insufficient)
- Client-facing deliverables: templates, branded reports, narratives (Phase 3.0+)
- Training-roadmap generation from mappings (Phase 3.0+)
- Live cloud-doc sync, web UI, or any colleague-facing tooling beyond static .xlsx exports
- Cross-function joins or analytics (deferred to Phase 2.0+ when ≥2 functions exist)

---

## 3. Locked Decisions (from intake brainstorm Q1-Q5)

| Decision | Value | Source |
|----------|-------|--------|
| Phase tier | Standard | Q1 |
| Canonical project slug | `hr-capabilities-skills-framework` | Q1 / O1 |
| Mapper model | Hybrid — agent proposes, human reviews and accepts/rejects | Q2 |
| Colleague access model | Read-only via .xlsx exports; colleague is non-technical | Q3 |
| Data layer | CSVs canonical (committed, diff-able); SQLite as derived index (regenerable, gitignored) | Q4 |
| Source-.xlsx handling | Gitignored as one-time inputs; README documents how to obtain | Q4(c) |
| Per-function CSV split | Yes — `mapping_hr.csv`; future `mapping_finance.csv` | Q4(b) |
| Rubric dimensions (1.0) | Relevance (High/Med/Low) + Centrality (Core/Supporting) + Status (workflow) + free-text rationale | Q5 |

---

## 4. Architecture

### 4.1 Repository layout

```
projects/hr-capabilities-skills-framework/
├── README.md                                       NEW — project overview, source-data instructions
├── *.xlsx                                          gitignored (source inputs)
├── phase-1.0-hr-mapping-poc/
│   ├── intake-prompt.md                            DONE — frozen brainstorm record
│   ├── spec.md                                     THIS FILE
│   ├── plan.md                                     written by superpowers:writing-plans
│   ├── working-CLAUDE.md                           created at build start
│   └── decisions-YYYY-MM-DD-<topic>.md             as needed during build
├── data/
│   ├── functions.yaml                              modularity hook: function registry
│   ├── lightcast_hr_skills.csv                     write-once after ingest (~284 rows)
│   ├── apqc_hcm_activities.csv                     write-once after ingest (98 rows)
│   ├── mapping_hr.csv                              THE deliverable; grows during build
│   └── rubric.md                                   human-readable rubric definition
├── scripts/
│   ├── ingest_xlsx.py                              .xlsx → CSV; idempotent; function-aware
│   ├── propose_mappings.py                         agent-driven proposal pass; idempotent
│   ├── build_index.py                              CSVs → transient SQLite (gitignored output)
│   ├── export_xlsx.py                              mapping CSV → reviewer-facing .xlsx
│   └── validate.py                                 schema + coverage + rubric-completeness checks
├── outputs/                                        gitignored; generated .xlsx + reports
└── tests/
    ├── test_ingest.py
    ├── test_export_roundtrip.py
    ├── test_rubric_schema.py
    ├── test_proposal_idempotency.py
    ├── test_functions_yaml.py
    └── test_validate.py
```

### 4.2 Pipeline

```
.xlsx (input, gitignored)
    │
    │  ingest_xlsx.py --function hr   (one-time per function; idempotent)
    ▼
data/lightcast_hr_skills.csv, data/apqc_hcm_activities.csv
    │
    │  propose_mappings.py --function hr [--batch 10]   (agent loop; idempotent)
    ▼
data/mapping_hr.csv  [status=Proposed for new rows]
    │
    │  HUMAN REVIEW   (edit status to Accepted/Rejected; add rationale; re-commit)
    ▼
data/mapping_hr.csv  [status=Accepted/Rejected; reviewed_by populated]
    │
    │  validate.py --function hr   (gate before export)
    │  export_xlsx.py --function hr
    ▼
outputs/apqc_hr_with_mappings.xlsx   →   colleague review (read-only)
    │
    │  feedback (verbal or markup) → manual re-edit of mapping_hr.csv
    ▼
re-export, re-review, until stable
```

**Idempotency contract:**
- `ingest_xlsx.py`: re-running yields identical CSVs (or fails loudly if source .xlsx changed)
- `propose_mappings.py`: only adds new `Proposed` rows for activity-skill pairs not yet present; never modifies non-Proposed rows
- `export_xlsx.py`: safe to re-run; output overwritten

---

## 5. Data Schemas

### 5.1 `lightcast_hr_skills.csv` (~284 rows; write-once)
| column | type | notes |
|--------|------|-------|
| `skill_id` | string | Stable identifier. Strategy: `lc_<lightcast_internal_id>` when the source workbook has a non-empty unique internal ID column; otherwise `lc_<sha256_12(normalized_skill_name + "\|" + category)>` where `normalized_skill_name = lower(trim(collapse_whitespace(skill_name)))` and `sha256_12` = first 12 hex chars of SHA-256. Build enforces uniqueness across all rows; collision = ingest failure. MUST NOT contain `__` (reserved for `mapping_id` separator). |
| `skill_name` | string | From Lightcast column C |
| `category` | string | "Human Resources" (filter value) |
| `subcategory` | string | If present in source |
| `description` | string | If present in source |
| `lightcast_url` | string | If present in source |

### 5.2 `apqc_hcm_activities.csv` (98 rows; write-once)
| column | type | notes |
|--------|------|-------|
| `activity_id` | string | APQC dotted ID, e.g., `7.1.1.1` (preserved as-is) |
| `activity_name` | string | From APQC tab 7.0, column matching activity name |
| `level` | int | Always `4` for this slice |
| `parent_process_id` | string | One level up in hierarchy |
| `parent_process_name` | string | |
| `description` | string | If present in source |

### 5.3 `mapping_hr.csv` (THE deliverable; grows during build)
| column | type | notes |
|--------|------|-------|
| `mapping_id` | string | Deterministic: `<activity_id>__<skill_id>` (enables idempotent proposal). Both `activity_id` and `skill_id` MUST NOT contain `__`; ingest enforces this. |
| `activity_id` | string | FK to `apqc_hcm_activities.csv` |
| `skill_id` | string | FK to `lightcast_hr_skills.csv` |
| `relevance` | enum | `High` \| `Med` \| `Low` |
| `centrality` | enum | `Core` \| `Supporting` |
| `status` | enum | `Proposed` \| `Accepted` \| `Rejected` \| `NeedsReview` |
| `rationale` | string | 1-3 sentences; **required** when `status` ∈ {Accepted, Rejected, NeedsReview}; optional for Proposed |
| `proposed_by` | string | Agent identifier (e.g., `claude-opus-4-7`) or human handle |
| `proposed_date` | date | ISO `YYYY-MM-DD` |
| `reviewed_by` | string | Human handle; blank until reviewed |
| `review_date` | date | Blank until reviewed |

### 5.4 `functions.yaml` (modularity hook — built but only HR populated in 1.0)
```yaml
functions:
  hr:
    display_name: "Human Resources"
    lightcast_filter:
      column: categoryName
      value: "Human Resources"
    apqc_filter:
      tab: "7.0"
      level_column: C
      level_value: 4
    mapping_csv: data/mapping_hr.csv
    rubric_path: data/rubric.md   # optional override hook for future functions
```

Adding `finance:` later = config entry + new input .xlsx files + per-function script edits at named seams (per §8 extension-seam contract).

---

## 6. Grading Rubric (`data/rubric.md`)

### 6.1 Relevance
- **High:** This skill is explicitly named or directly described by the activity (e.g., "talent acquisition" on "Recruit candidates").
- **Med:** This skill is implicitly required to perform the activity well (e.g., "data analysis" on "Evaluate workforce metrics").
- **Low:** This skill is occasionally useful but not characteristic of the activity (e.g., "presentation skills" on "Process payroll").

### 6.2 Centrality
- **Core:** Without this skill, the activity cannot be performed at adequate quality.
- **Supporting:** Useful adjunct that improves performance but is not essential.

### 6.3 Status workflow
- `Proposed` (agent-generated; awaiting review)
- → `Accepted` (skill kept in mapping; included in export)
- → `Rejected` (skill removed from export; row retained for audit trail)
- → `NeedsReview` (flagged for colleague input or further investigation)

### 6.4 Coverage targets (advisory, surfaced by `validate.py`; not enforced as build failures)
- Every activity should have ≥1 Accepted Core mapping. Activities with 0 Accepted mappings are auto-flagged.
- Skills with zero Accepted mappings across all activities are auto-flagged (potentially out-of-scope skills).

---

## 7. Output Deliverable for Colleague

`outputs/apqc_hr_with_mappings.xlsx` — generated by `export_xlsx.py`:

**Tab 1: `HCM Activities` (mirrors source APQC tab 7.0)**
- Original columns preserved in original order
- Column F populated with comma-separated Accepted skill names (the user's pre-added column)
- New column G: `Mapping count` (integer)
- New column H: `Core skill names` (comma-separated subset of column F where `centrality=Core`)

**Tab 2: `Rubric`**
- Rendered version of `data/rubric.md` as a table

**Tab 3: `Audit`**
- All `Accepted` and `Rejected` mappings with full rationale, reviewer, dates
- Lets the colleague see what was considered and dismissed (defensible methodology)

---

## 8. Modularity Hooks (designed; not exercised in 1.0)

| Hook | Phase 1.0 state | Phase 2.0+ activation |
|------|-----------------|------------------------|
| `functions.yaml` registry | Built, only `hr:` populated | Add `finance:`, `it:`, etc. — config-driven for declared seams (filters, paths, rubric override); per-function script edits expected for source-schema variations |
| Function-aware scripts (`--function` arg) | Implemented; defaults to `hr` for ergonomics | New functions just pass `--function finance` |
| Per-function rubric override (`rubric_path` in functions.yaml) | Stub field present in YAML; unused | Populate when finance/IT need different dimensions |
| Cross-function SQLite partition (`function` column in mapping table) | Schema reserved; single-function in 1.0 | Joins enabled when ≥2 functions live |

Phase 1.0 must NOT add finance-specific logic, additional rubric dimensions, or any colleague-facing tooling beyond the .xlsx export. These are out-of-scope per §2.

**Extension-seam contract (1.0).** A new function gets first-class config support for: filter declaration (Lightcast category column/value, APQC tab/level), output CSV paths (`mapping_csv`), and rubric override (`rubric_path`). Source-schema variations — different source-column names, multi-sheet workbooks, alternative ID strategies, function-specific filter shapes — require per-function script edits at **named seams** in `ingest_xlsx.py` (one filter+column-mapping function per declared `function`) and `propose_mappings.py` (rubric-prompt assembly). The 1.0 promise is "documented extension seams + minimal per-function code", **not** "config-only extension". The seams are tested by `test_functions_yaml_load`; the per-function-code expectation is documented in README.

---

## 9. Testing Strategy

Per workspace TDD convention (`superpowers:test-driven-development`). All tests in `tests/` using pytest.

| Test | Verifies |
|------|----------|
| `test_ingest_idempotent` | Two consecutive runs of `ingest_xlsx.py` produce byte-identical CSVs |
| `test_ingest_filters` | Lightcast HR filter yields exactly 284 rows; APQC tab 7.0 + Level 4 yields exactly 98 rows |
| `test_mapping_schema` | Every row in `mapping_hr.csv` conforms: valid enums, FK integrity to activity/skill CSVs, rationale-when-Accepted-or-Rejected |
| `test_export_roundtrip` | Export to .xlsx then re-read → derived `mapping_hr.csv` view is unchanged |
| `test_rubric_completeness` | Every `Accepted` row has non-empty `rationale`, `reviewed_by`, `review_date` |
| `test_coverage_report` | `validate.py --coverage` correctly identifies activities with 0 Accepted mappings |
| `test_proposal_idempotency` | `propose_mappings.py` rerun does not modify existing non-`Proposed` rows |
| `test_functions_yaml_load` | `functions.yaml` parses; `hr` entry resolves all expected fields |

Integration test for live LLM call in `propose_mappings.py` deferred to plan-phase decision (mock vs. small real call).

---

## 10. Open Items & Risks

These are flagged for resolution during build phase; none are blocking for spec approval.

1. **APQC activity ID format.** APQC uses dotted hierarchical IDs (e.g., `7.1.1.1`). Spec preserves these as-is; build must verify Excel doesn't auto-convert to floats.
2. **Proposal model choice.** Which LLM does `propose_mappings.py` call? Default suggestion: same model as the operating session (currently Claude Opus 4.7). CLI flag `--model` for override.
3. **Excel lockfile collision.** Source .xlsx open in Excel will fail ingest. `ingest_xlsx.py` must surface a clear, actionable error.
4. **Cost cap on proposal pass.** 98 activities × candidate-skill scoring at ~Opus rates could be material. Default `--batch 10` lets user sample quality before committing to full run; build should also surface estimated cost upfront.
5. **Source-of-truth divergence with original APQC xlsx.** The user has already added a "LightCast skill(s)" column to the source xlsx (per INSTRUCTION). Phase 1.0 ignores any pre-populated values in that column (treats source xlsx as unmodified inputs). If the user has already populated it with judgment data they want preserved, that's a pre-build seeding step — flag for confirmation before ingest.

---

## 11. Acceptance Criteria

Phase 1.0 is complete when ALL of the following hold:

1. `data/lightcast_hr_skills.csv` exists with exactly 284 rows; schema-valid.
2. `data/apqc_hcm_activities.csv` exists with exactly 98 rows; schema-valid.
3. `data/mapping_hr.csv` exists with every row schema-valid; every `Accepted`, `Rejected`, and `NeedsReview` row has non-empty `rationale`; every `Accepted` row additionally has non-empty `reviewed_by` and `review_date` (per §5.3 + §6).
4. `validate.py --function hr` exits 0; coverage report attached to readout.
5. `outputs/apqc_hr_with_mappings.xlsx` generated, contains all three tabs (HCM Activities, Rubric, Audit), reviewed with colleague at least once, feedback incorporated.
6. All tests in `tests/` pass.
7. `functions.yaml` registry exists with `hr:` entry; README documents the extension-seam contract per §8 (config-driven seams vs. per-function script edits expected for source-schema variations).
8. README documents how to obtain source .xlsx, run the pipeline, and add a new function.
9. Phase readout (`phase-1.0-hr-mapping-poc/readout.md`) summarizes: mappings produced (counts by status × centrality), unresolved gaps, rubric tweaks observed, modularity hook validation status.
10. Standard-tier reviews complete: spec dual-reviewed (this gate), build standard-reviewed, closeout dual-reviewed.

---

## 12. Out-of-Scope / Future Phases (provisional)

| Phase | Scope |
|-------|-------|
| 2.0 | Add second function (TBD: finance most likely). Validates modularity hooks. |
| 2.x | AI-augmentability rubric dimension as a separate analysis pass on stable HR mapping. |
| 3.0 | Client-facing deliverable templates (PDF reports, dashboards). |
| 3.x | Training-roadmap generation from mappings. |
| 4.0 | Cross-function analytics (skill overlap, gap matrices across functions). |

---

*Spec drafted by Claude Code, 2026-04-30. User-approved 2026-04-30. Codex adversarial review pass 1 (BLOCK B2 M5 m2) at `daea687`; B1 + B2 amendments adopted at `d6a14e0`; Codex pass-2 delta review (PASS B0/M0/m0) at `daea687`. Standard-tier dual-spec-gate CLEARED. Pass-1 MAJORs (M1-M5) and MINORs (m1, m2) deferred to plan-phase per pass-1-author intent — durable in `intake-prompt.md` REVIEW HISTORY blocks. Ready for `superpowers:writing-plans`.*
