---
**Tier:** Standard
**Phase:** 1.0 — HR Mapping POC
**Project:** hr-capabilities-skills-framework
**Status:** Brainstorm complete; design approved; spec drafted at `spec.md`. Awaiting user spec review, then Codex adversarial review per Standard-tier dual-spec-gate.
**Date frozen:** 2026-04-30
---

## BACKGROUND
I am working with a colleague to build a synthesized HR capabilities & skills framework that will ultimately expand to cover other business functional areas as well. This project is kicking off our framework development efforts with an initial proof-of-concept function (HR), so our planning and build efforts should be executed in a modular/flexible way that will allow us to layer in additional capabilities/skills, functions, and training efforts on the starting point that this project provides. Long-term, this framework should serve as a basis for client-facing revenue streams resulting from helping clients with organizational and operating model design that includes AI optimization opportunities grounded in this framework.

## ROLE
You are the world's leading expert in evaluating and synthesizing organizational and skill frameworks to support teams in understanding their current needs; identifying personnel and skill gaps; and designing and implementing training roadmaps to help diverse functional teams adapt to current AI and other industry pressures.

## INSTRUCTION
The Lightcast Skills Framework ("C:\Users\lukem\Desktop\claude-workspace\projects\hr-capabilities-skills-framework\Lightcast Skills Framework.xlsx"), when filtered on "Human Resources" categoryName (column G), returns 284 distinct skills under skillName (column C). The APQC Process Classification Framework ("C:\Users\lukem\Desktop\claude-workspace\projects\hr-capabilities-skills-framework\APQC Process Classification Framework (PCF) - Cross-Industry - Excel Version 7.4_0.xlsx") has a dedicated "Develop and Manage Human Capital" tab on tab 7.0, that filters to 98 discreet activities when column C is filtered on Level 4. I have added a "LightCast skill(s)" column to column F of Tab 7.0. The goal is to analyze the 98 Activities (level 4) in the filtered APQC tab 7.0 and determine which skills (Lightcast framework, column C) from the Lightcast Skills Framework (filtered on Human Resources in column G) should be added to the blank LightCast skill(s) column in the APQC workbook. Each APQC Activity may have 0, 1, or 2+ LightCast skills added depending on fit, and the same LightCast skills can be applied to multiple APQC Activities as appropriate. 

We will need to develop standardized evaluation & grading criteria so that we can apply some rigor to our workflow, and also that the workflow can be expanded to include other skills and functions in the future.

## EXAMPLE
None yet.

## FORMAT
Please keep all clarifying questions and work outputs in this working file to save tokens and context; terminal chat should be for brief handoffs and updates ONLY.
Additionally, agents analyzing excel workbooks can be very token-hungry. Should we aim to input the frameworks into another format (SQL database or other?) in order to make data manipulation more efficient for agents?

---

# BRAINSTORM — CLARIFYING Q&A

> Locus per user instruction: all Q&A and design iteration happens in this file.
> Process: `superpowers:brainstorming` skill (one question at a time).
> Terminal chat = pointers only.

## Pre-question observations (Claude Code, 2026-04-30)

**O1 — Slug ambiguity.** Two parallel directories exist:
- `projects/hr-skills-framework/` — contains this populated prompt
- `projects/hr-capabilities-skills-framework/` — contains the two .xlsx data files + a stub prompt

The workspace also already has `projects/skills-framework/` (the Claude-skills meta project — unrelated). To avoid confusion across `INDEX.md`, state files, and future cross-references, this project needs one canonical slug. My recommendation is `hr-capabilities-skills-framework` because (a) it matches the BACKGROUND wording, (b) it disambiguates from `skills-framework`, and (c) it leaves room for non-HR variants under a sibling pattern (`finance-capabilities-skills-framework`, etc.). Confirmed in Q2.

**REPONSE** My apologies - goal was to have all files uner your recommended project folder (hr capabilities skills framework). Need to migrate all files and delete the stale folder.

**O2 — Scope feels Standard tier, not Micro/Small.** Per `docs/rubrics/review-protocol.md` Section 12, this prompt spans: (a) data ingest/format decision, (b) 98 × N mapping with grading rubric, (c) modular architecture for future functions, (d) tooling/scripts to make the mapping reproducible, (e) long-term client-revenue framing. Enough to warrant dual review at intake + spec, not a Micro skip. Q1 confirms.

**RESPONSE** Standard is fine

**O3 — Phase-1.0 scope vs future phases.** Prompt names HR as a proof-of-concept and explicitly defers other functions. Right move: design Phase 1.0 narrowly as **HR mapping + grading rubric + modular data layer**, while documenting modularity-extension *hooks* (not building them). Other functions become Phase 2.0+ or sibling projects. Proposed explicitly in design section later.

**RESPONSE** Agree

**O4 — Data-format question is architectural, not a side note.** Excel-direct, CSV-extracted, SQLite, DuckDB, or pandas/Parquet are all viable. Each has different agent-token-cost vs. workflow-friction tradeoffs. Will be a dedicated approach-comparison in the brainstorm.

**RESPONSE** Fair enough. Token efficiency is a high priority, but needs to be feasible for the user to track changes in some way as well.

---

## Q1 — Phase tier declaration (mandatory first question per AGENTS.md §12)

Per `docs/rubrics/review-protocol.md` Section 12, the FIRST clarifying question on any new phase is the **review tier**, which governs how much Codex review the phase receives:

| Tier | When to pick | Review regime |
|------|--------------|---------------|
| **Micro** | Truly trivial — single doc, single small fix, no architectural decisions | Skip intake + spec; 1 review at build |
| **Small** | One narrow deliverable, contained blast radius, mostly mechanical | 1 review per gate (intake / spec / build / closeout) |
| **Standard** | Architectural decisions, multi-artifact, modularity matters, client-facing implications down the line | Dual review at intake + spec; standard at build; dual at closeout |
| **Large** | Cross-project, multi-phase coordination, irreversible system-level changes | Dual at every gate + extra audit |

**My recommendation: `Standard`.** Reasoning:
- Architectural decision (data-storage format) affects every future function's pipeline
- Modularity decisions here lock in (or unlock) future functions
- Eventual client-revenue framing means rubric and mapping methodology matter reputationally
- But still a contained POC, not multi-quarter cross-project, so not Large

**Question:** Confirm `Standard` tier? Or argue for `Small` (lighter review) / `Large` (heavier review)?

*(Answer below this line, then I'll post Q2 — slug confirmation.)*

### Q1 — your answer: Fine with standard. Answered the other Questions above as well.

---

## Locked-in answers (Claude Code, 2026-04-30)

- **Tier:** Standard
- **Canonical slug:** `hr-capabilities-skills-framework` (migration complete; stale `projects/hr-skills-framework/` removed; this file now lives at the canonical location)
- **Phase 1.0 scope:** narrow — HR mapping + grading rubric + modular data layer; modularity *hooks* documented but not implemented
- **Data-format constraint:** token-efficient AND user must be able to track changes (eliminates pure-Excel-as-source AND pure-binary-DB-as-source extremes; favors approaches that leave a diff-able trail)

---

## Q2 — Who is the mapper? (agent role in the workflow)

This is the most pivotal architectural question because it dictates the data layer, the rubric design, and the review/audit pipeline. Three plausible models:

| Model | Mapper | Reviewer | What this implies |
|-------|--------|----------|-------------------|
| **A. Agent-led** | LLM agent (Claude or Codex) proposes Lightcast→APQC mappings for all 98 activities in one or batched passes | You (and colleague) review/accept/reject | Need: deterministic pipeline, prompt + rubric as code, eval set with gold mappings, audit trail per activity, idempotent re-runs |
| **B. Human-led** | You and/or colleague decide each mapping yourselves | Agent assists with search ("show me all Lightcast skills matching 'recruiting'") and consistency checks | Need: ergonomic CLI/notebook for search and recording decisions; grading rubric is a *style guide* you follow manually |
| **C. Hybrid (proposal-then-review)** | Agent proposes top-N candidate mappings + confidence per activity; you/colleague accept, edit, or override | Agent re-evaluates if rubric changes | Need: both pipelines from A and the consistency tooling from B; richer schema (proposed vs. final, reviewer notes, override reasons) |

**My recommendation: C (Hybrid).** Reasoning:
- Pure-A risks low-quality mappings being rubber-stamped — and 98 activities × 284 candidates is where LLMs hallucinate plausibly-wrong matches. Without human ground truth, the eval can't be calibrated.
- Pure-B negates the "AI optimization" framing in BACKGROUND and burns your time. Token efficiency was named a high priority — that collapses if the human is the only mapper.
- Hybrid lets the agent do the high-recall first pass (cheap, fast) and routes high-stakes judgment (which of N plausible skills is *right*) to humans — and produces an audit trail you can later show clients as evidence of methodology rigor (the "client-facing revenue" framing).
- Hybrid naturally generates a gold-mapping eval set as a side effect of human review — useful when the framework expands to other functions.

**Question:** Pick A / B / C, or describe a different split.

**Sub-question:** If C, does your colleague have hands-on access to the workspace files (running scripts, editing artifacts in this repo) or only sees outputs (Excel exports, summary docs)? This affects the data-format choice in a later question.

**RESPONSE** C - Colleague only sees outputs

### Q2 — your answer: C (Hybrid). Sub-question on colleague access pending in Q3.

---

## Q3 — Colleague access model

You're working with a colleague (per BACKGROUND), but this workspace is a personal environment ("Sole user/developer" per global CLAUDE.md). Before we lock the data layer (Q4) we need to know how the colleague participates. Pick one — or describe an alternative:

| Option | Colleague workflow | Implications |
|--------|--------------------|--------------|
| **A. Read-only outputs** | Colleague sees Excel exports, summary docs, or PDFs you generate; doesn't touch repo files | Repo can use any internal format (SQLite, Parquet); export-to-xlsx becomes a built deliverable in the pipeline |
| **B. Excel round-trip** | Colleague edits the APQC .xlsx directly (their own copy or a shared one); you reconcile their edits back into the repo | Excel must remain *a* source of truth at every checkpoint; pipeline needs xlsx-import/diff/export tooling; risk of merge conflicts |
| **C. Full repo collaborator** | Colleague clones the repo, runs scripts, edits files, commits | Full git workflow available; can use any format; need to confirm they have Python + tooling set up |
| **D. Shared cloud doc** | Mapping lives in a Google Sheet / SharePoint Excel; agent reads/writes via API or scheduled sync | Complicates the data layer (live external dependency); good for live collaboration; bad for diff-able audit trail |

**My recommendation depends on what's actually true** — but for *most* personal-workspace + 1 colleague setups, **A (Read-only outputs)** is the lowest-friction path: you own the canonical state in the repo (SQLite or CSV-as-source), you generate the colleague's view as an .xlsx export, and their feedback comes back as comments/markup that you re-incorporate. This keeps token efficiency, change-tracking, and a clean audit trail intact, at the cost of asynchronous-only collaboration.

**Question:** A / B / C / D? And one practical detail — is the colleague technical (comfortable with CSV/CLI/git) or non-technical (Excel only)?

### Q3 — your answer: A; colleague is non-technical; we would review excels with the colleague after the fact

---

## Q4 — Data layer (answers your FORMAT-section question directly)

**Constraints we've now locked:**
- Token-efficient (your priority)
- Diff-able / change-trackable (your priority)
- Agent both reads AND writes the mapping (Hybrid model from Q2)
- Output deliverable to colleague is an .xlsx export (Q3); colleague never reads the internal format
- Modular: same pipeline must absorb finance/IT/etc. later

Three approaches:

| Option | Source of truth | Output | Pros | Cons |
|--------|-----------------|--------|------|------|
| **A. CSV-as-source** | `data/lightcast_hr_skills.csv`, `data/apqc_hcm_activities.csv`, `data/mapping_hr.csv` (one row per activity-skill pair, with status/confidence/rationale columns) | `outputs/apqc_hr_with_mappings.xlsx` regenerated from mapping CSV via script | Plain text → git diff is human-readable; agent loads minimum bytes (just the columns it needs); trivially extensible per function (`mapping_finance.csv`); zero binary deps beyond pandas/openpyxl for export | No FK enforcement (skill IDs could drift); joins/aggregations require pandas in scripts; single very-wide CSV gets unwieldy at 10+ functions (mitigated by per-function files) |
| **B. SQLite-as-source** | `data/framework.db` with tables `skills`, `activities`, `mappings`, `mapping_history` | Same xlsx export, plus ad-hoc SQL queries | FK constraints catch typos; joins are trivial; richer queries for consistency checks; ergonomic for grading rubric ("how many activities have ≥1 mapping per skill category?") | Binary file → git-diff loses readability (mitigations: `sqldiff`, commit a CSV snapshot alongside, or DB lives outside git with reproducible build script); higher tooling barrier; agent needs query plan, not just file read |
| **C. Hybrid: CSV-as-source + SQLite as derived index** | CSVs are canonical (committed, diff-able); a build script loads them into SQLite when query power is needed (not committed, regenerable) | Same xlsx export; SQLite available transiently for analysis | Best of both — diff-able audit trail AND query power on demand; SQLite never needs to be in git so no binary-diff problem | Slight extra complexity (need `build_index.py`); two formats to keep in sync (mitigated because CSV is one-way source, SQLite is derived) |

**My recommendation: C (Hybrid: CSV-source + derived SQLite).** Reasoning:
- CSV is the only format where "track changes" actually means "open the diff and read what changed in plain English." For client-facing methodology rigor (the long-term framing), this is gold — every mapping decision has a commit story.
- SQLite gives you (and the agent) the query horsepower needed for the grading rubric's consistency checks (e.g., "find activities that share ≥3 skills — are they really distinct?") without polluting git.
- Token efficiency: the agent reads `mapping_hr.csv` (a few KB) instead of parsing a 5MB xlsx with all 32k Lightcast skills. Order of magnitude savings on every mapping pass.
- Modularity: each new function adds one CSV pair (skills + activities) and one mapping CSV. The SQLite build script is generic.

**Sub-decisions baked into recommendation C:**
1. **One-time ingest:** Phase 1.0 starts with a script that reads the two .xlsx files once and produces clean filtered CSVs (Lightcast filtered to `categoryName == "Human Resources"`, APQC filtered to tab 7.0 + Level 4). The .xlsx files are then read-only inputs (or moved out of the repo entirely if too large for git).
2. **Mapping CSV schema (draft, will refine in Q5):** `activity_id, activity_name, skill_id, skill_name, status, confidence, rationale, proposed_by, reviewed_by, decision_date`
3. **Round-trip:** `export_apqc_xlsx.py` writes column F of the APQC tab from `mapping_hr.csv`, joining on `activity_id`. Idempotent.

**Question:** Approve C? Any pushback on:
- (a) the one-time ingest model (vs. re-reading xlsx every run)?
- (b) the per-function mapping-CSV split (vs. one global mapping table with a `function` column)?
- (c) the .xlsx files staying in repo, or should they move to a non-git location (they're ~MB-scale and unchanged after ingest)?

### Q4 — your answer: Agree on Hybrid C plus sub-questions

**Confirmed sub-decisions:**
- (a) One-time ingest into CSVs ✓
- (b) Per-function mapping CSVs (`mapping_hr.csv`, future `mapping_finance.csv`, etc.) ✓
- (c) Source .xlsx files: gitignored as one-time inputs; document in README how to obtain. (Confirm or override below if you want them committed instead.)

---

## Q5 — Grading rubric dimensions (the "rigor" you asked for)

Your prompt called for "standardized evaluation & grading criteria." A skills-mapping rubric usually has 2-4 dimensions per mapping. More than that and reviewer fatigue tanks consistency; fewer than 2 and you can't disagree productively. Common dimensions in org-design practice:

| Dim | What it measures | Scale | Trade-off |
|-----|------------------|-------|-----------|
| **Relevance / fit** | Does this skill belong on this activity at all? | High / Med / Low — or 1-5 | The minimum dimension; without it, you have no rubric |
| **Centrality** | Is this skill core to performing the activity, or just useful? | Core / Supporting (binary) | Helps prioritize which mappings matter most for downstream training/AI-optimization decisions; adds reviewer time |
| **Confidence** | How sure is the rater about their relevance judgment? | Low / Med / High | Separates "I'm certain this is a Med-fit" from "this might be a High-fit but I'm unsure" — useful in hybrid review |
| **AI-augmentability** | Is this skill a likely AI-optimization target (vs. inherently human)? | Yes / Partial / No | Directly serves the long-term client-revenue framing in BACKGROUND; can be deferred to a later phase if you want a leaner POC |
| **Status** | Workflow state | Proposed / Accepted / Rejected / Needs-review | Not really a rubric dimension but a process field — required for the hybrid workflow |

**My recommendation for Phase 1.0:** start with **Relevance + Centrality + Status** (plus a free-text `rationale`). Reasoning:
- Three rubric dimensions × 98 activities × ~3-5 candidate skills each ≈ 1,000–1,500 micro-judgments. Manageable.
- **Relevance** is non-negotiable — the rubric needs at least one quality axis.
- **Centrality** earns its weight because it directly informs the eventual training-roadmap output (clients want to know which skills are foundational vs. nice-to-have).
- **Confidence** I'd defer — in the hybrid model, confidence is implicit in the agent's proposed scores and the human's accept/reject decision. Adding an explicit field doubles reviewer effort for marginal gain at POC stage.
- **AI-augmentability** I'd defer to Phase 2.0 — it's a separate analysis pass best done after the base mapping is stable. Adding it now risks anchoring the base mapping on AI-optimization concerns instead of on what the activity actually requires.

**Question:**
- Approve **Relevance + Centrality + Status + rationale**?
- Or argue for a different combination (add Confidence, add AI-augmentability now, drop Centrality, etc.)?

### Q5 — your answer: Agree with starting with just Relevance + Centrality + Status to start. Consider adding additional factors as we prove out the matrix

---

# DESIGN — Phase 1.0 (proposed; awaiting your approval before spec authoring)

> Read each section (D1-D9) and flag any you want revised. Once you approve all sections, I write the formal spec to `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` and ask you to review it before invoking writing-plans.

## D1 — Goal & Non-goals

**Phase 1.0 goal:** Produce a complete, reviewer-validated mapping of all 98 APQC HCM Level-4 activities to relevant Lightcast HR skills, captured in a diff-able schema with a documented rubric, exportable as an .xlsx for colleague review. The pipeline must be modular enough that adding a second function (finance, IT, etc.) requires only new input CSVs + a function-spec entry — no architectural changes.

**Non-goals (deferred, explicitly):**
- Mapping any non-HR function (Phase 2.0+)
- AI-augmentability scoring (Phase 2.x — separate analysis pass on stable base mapping)
- Confidence scoring as a separate dimension (will reconsider after POC if Centrality alone proves insufficient)
- Client-facing deliverables (templates, reports) — Phase 3.0+
- Training-roadmap generation from mappings — Phase 3.0+
- Live cloud-doc sync, web UI, or any colleague-facing tooling beyond .xlsx exports

---

## D2 — Locked decisions (recap)

| Decision | Value | Source |
|----------|-------|--------|
| Tier | Standard | Q1 |
| Slug | `hr-capabilities-skills-framework` | Q1/O1 |
| Mapper model | Hybrid (agent proposes, human reviews) | Q2 |
| Colleague access | Read-only via .xlsx exports; non-technical | Q3 |
| Data layer | CSVs canonical (committed, diff-able); SQLite as derived index (regenerable, gitignored) | Q4 |
| Rubric dimensions | Relevance + Centrality + Status + free-text rationale | Q5 |
| Source .xlsx files | Gitignored as one-time inputs; README documents how to obtain | Q4(c) |
| Per-function CSV split | Yes — `mapping_hr.csv`, future `mapping_finance.csv` | Q4(b) |

---

## D3 — Repository layout

```
projects/hr-capabilities-skills-framework/
├── hr-skills-framework_prompt-working file.md   ← this file
├── README.md                                     ← project overview, how to obtain source xlsx
├── phase-1.0-hr-mapping-poc/
│   ├── spec.md                                   ← formal spec (not yet written)
│   ├── plan.md                                   ← writing-plans output (later)
│   ├── intake-prompt.md                          ← copy of this file's prompt section, frozen
│   └── working-CLAUDE.md                         ← live working notes during build
├── data/
│   ├── functions.yaml                            ← function registry (modularity hook)
│   ├── lightcast_hr_skills.csv                   ← extracted, filtered (284 rows)
│   ├── apqc_hcm_activities.csv                   ← extracted, filtered (98 rows)
│   ├── mapping_hr.csv                            ← THE deliverable (one row per activity-skill pair)
│   └── rubric.md                                 ← human-readable rubric definition
├── scripts/
│   ├── ingest_xlsx.py                            ← .xlsx → CSV (idempotent, function-aware)
│   ├── propose_mappings.py                       ← agent-driven proposal pass
│   ├── build_index.py                            ← CSVs → transient SQLite (gitignored output)
│   ├── export_xlsx.py                            ← mapping CSV → reviewer-facing .xlsx
│   └── validate.py                               ← schema + coverage + consistency checks
├── outputs/                                      ← gitignored; generated .xlsx + reports
└── tests/
    ├── test_ingest.py
    ├── test_export_roundtrip.py
    └── test_rubric_schema.py
```

**Source .xlsx files:** stay where they are now (`projects/hr-capabilities-skills-framework/*.xlsx`) but are gitignored. Treated as one-time inputs.

---

## D4 — Data layer schemas

**`lightcast_hr_skills.csv`** (284 rows, write-once after ingest)
```
skill_id, skill_name, category, subcategory, description, lightcast_url
```

**`apqc_hcm_activities.csv`** (98 rows, write-once after ingest)
```
activity_id, activity_name, level, parent_process_id, parent_process_name, description
```

**`mapping_hr.csv`** (THE deliverable; grows during build)
```
mapping_id, activity_id, skill_id, relevance, centrality, status, rationale, proposed_by, proposed_date, reviewed_by, review_date
```
- `mapping_id`: stable string `<activity_id>__<skill_id>` (deterministic; enables idempotent re-proposal)
- `relevance`: `High` | `Med` | `Low`
- `centrality`: `Core` | `Supporting`
- `status`: `Proposed` | `Accepted` | `Rejected` | `NeedsReview`
- `rationale`: free-text (1-3 sentences); required for Accepted/Rejected, optional for Proposed
- `proposed_by`: agent name (e.g., `claude-opus-4-7`) or human handle
- `reviewed_by`: human handle (blank until reviewed)

**`functions.yaml`** (modularity hook — registers active functions)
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
```
Adding finance later = appending a `finance:` block + dropping new input .xlsx files. Scripts read this registry; no code changes.

---

## D5 — Mapping pipeline (the build)

```
.xlsx (input)
    ↓ ingest_xlsx.py  (one-time per function)
CSVs (lightcast_hr_skills, apqc_hcm_activities)
    ↓ propose_mappings.py  (agent: for each activity, propose top-N skills with rubric scores)
mapping_hr.csv [status=Proposed for new rows]
    ↓ HUMAN REVIEW  (you flip status to Accepted/Rejected, edit rationale)
mapping_hr.csv [committed; status=Accepted/Rejected]
    ↓ export_xlsx.py
outputs/apqc_hr_with_mappings.xlsx  →  colleague review
    ↓ colleague feedback (verbal or markup)
mapping_hr.csv updated (re-commit)
```

**Idempotency:** `propose_mappings.py` is safe to re-run — it skips activity-skill pairs that already have a non-Proposed status, and only adds new Proposed rows for gaps. Lets you iterate on the proposal prompt without losing review work.

**Cost control:** `propose_mappings.py` runs in batches (default 10 activities/batch) so you can review quality after a small sample before committing to the full 98.

---

## D6 — Grading rubric (operationalized)

`data/rubric.md` defines:

**Relevance**
- **High:** This skill is explicitly named or directly described by the activity (e.g., "talent acquisition" skill on "Recruit candidates" activity)
- **Med:** This skill is implicitly required to perform the activity well (e.g., "data analysis" on "Evaluate workforce metrics")
- **Low:** This skill is occasionally useful but not characteristic (e.g., "presentation skills" on "Process payroll")

**Centrality**
- **Core:** Without this skill, the activity cannot be performed at adequate quality
- **Supporting:** Useful adjunct that improves performance but isn't essential

**Status workflow**
- `Proposed` → `Accepted` (skill stays in mapping) | `Rejected` (kept for audit trail; not in export) | `NeedsReview` (flagged for colleague input)

**Coverage targets** (advisory, not enforced):
- Every activity should have ≥1 Accepted Core mapping
- Activities with 0 Accepted mappings get auto-flagged in `validate.py` for review

---

## D7 — Output deliverable for colleague

`outputs/apqc_hr_with_mappings.xlsx` — generated by `export_xlsx.py`:
- Same structure as the original APQC workbook (so it looks familiar)
- Column F populated with comma-separated Accepted skill names
- New columns G-I added: `Centrality (per skill)`, `Mapping count`, `Rationale (top mapping)`
- A second tab `Rubric` containing the rubric.md content rendered as a table
- A third tab `Audit` containing all Accepted+Rejected mappings with rationales (so colleague can see what was considered and dismissed)

This becomes the single artifact you walk through with the colleague.

---

## D8 — Modularity hooks (designed; not built in 1.0)

These are deliberately *placeholders* in the design — Phase 2.0 wires them up:

1. **`functions.yaml` registry** — built in 1.0, but only `hr:` populated. Adding `finance:` is a config change, not code.
2. **Generic scripts** — `ingest_xlsx.py`, `propose_mappings.py`, `export_xlsx.py` all take `--function hr` arg from day one. Defaulting to HR is fine for the POC.
3. **Per-function rubric override** — `data/rubric.md` is HR-specific; design includes a `data/<function>/rubric.md` override pattern for when finance needs different dimensions. Not implemented unless used.
4. **Cross-function mapping joins** — deferred to Phase 2.0+; SQLite schema is designed to support `function` as a partition key when needed.

---

## D9 — Testing strategy

Per workspace convention (TDD via `superpowers:test-driven-development`):

| Test | What it verifies |
|------|------------------|
| `test_ingest_idempotent` | Ingesting xlsx twice produces identical CSVs |
| `test_ingest_filters` | HR filter on Lightcast yields exactly 284 rows; APQC tab 7.0 + Level 4 yields exactly 98 |
| `test_mapping_schema` | All rows in `mapping_hr.csv` conform to schema (valid enums, required fields populated by status) |
| `test_export_roundtrip` | Export to .xlsx then re-parse → mapping_hr.csv is unchanged |
| `test_rubric_completeness` | Every Accepted row has non-empty `rationale` and `reviewed_by` |
| `test_coverage_report` | `validate.py --coverage` lists activities with 0 Accepted mappings |
| `test_proposal_idempotency` | `propose_mappings.py` rerun does not modify existing non-Proposed rows |

No integration test yet for `propose_mappings.py` against a real LLM — that's a build-phase decision (mock vs. small real call). Will surface in spec.

---

## D10 — Open items / design follow-ups (non-blocking)

These are flagged for the spec or build but don't need to be resolved now:
- **Skill ID stability:** Lightcast doesn't always have stable IDs across export versions. Spec needs to confirm whether we hash on `skill_name` or use Lightcast's internal ID column (TBD via xlsx inspection during ingest implementation).
- **APQC activity ID format:** APQC uses dotted hierarchical IDs (e.g., `7.1.1.1`). Spec should confirm we preserve these as-is.
- **Proposal model choice:** Which LLM does `propose_mappings.py` call? Default suggestion: same model as the operating session (Claude Opus 4.7 currently). Allow override via CLI flag.
- **Excel lockfile handling:** If you have the .xlsx open in Excel, ingest will fail. `ingest_xlsx.py` needs a clear error message.

---

## Approval prompt

**Please review D1-D10 and flag any sections you want changed.** If you reply "all good" or similar, I'll:
1. Move this prompt content to the canonical phase-artifact filename (`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md`)
2. Write the formal spec at `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` based on this design + locked answers
3. Self-review the spec (placeholder/consistency/scope/ambiguity scan)
4. Ask you to review the spec
5. After your spec approval, per the workspace's design-review-gate convention, send the spec to Codex for adversarial review *before* invoking `superpowers:writing-plans` (per memory feedback: spec gets dual review at Standard tier under §12)

### Your review: Approved





## REVIEW HISTORY — Codex spec adversarial 2026-04-30 pass 1

# Codex spec adversarial review — hr-capabilities-skills-framework Phase 1.0
**Date:** 2026-04-30
**Pass:** 1
**Verdict:** BLOCK
**Counts:** B2 M5 m2

## BLOCKERs
B1: Stable ID strategy is deferred even though mapping identity and idempotency depend on it.
- Where: spec.md §5.1 lines 127-130, §5.3 lines 147-150, §10 lines 256-260
- Why blocking: `mapping_id` is the primary idempotency key, but `skill_id` is explicitly unresolved until build. If the build later chooses a different ID source or a hash fallback, every proposed/reviewed mapping key changes and previously rejected/accepted rows may no longer be recognized. That is a contract hole in the core data model, not an implementation detail.
- Suggested fix: Decide the canonical skill identifier in the spec before planning. For example: `skill_id = Lightcast internal ID when present; otherwise lc_<sha256(normalized skill_name + category)>`, with normalization rules and a validation test that fails on duplicate generated IDs.

B2: The future-function modularity promise is not supported by the declared function registry.
- Where: spec.md §1 lines 11-15, §5.4 lines 162-178, §8 lines 224-233, §11 lines 279-280
- Why blocking: The spec repeatedly promises that adding finance/IT later is a config-only change with no script/design changes, but `functions.yaml` only records filter values, `mapping_csv`, and `rubric_path`. It does not declare source workbook paths, source sheet/table identifiers, output skill/activity CSV paths, skill-name/id columns, activity-name/id columns, or per-function schema variations. A future function would almost certainly require hard-coded script knowledge or naming conventions not stated in the spec.
- Suggested fix: Either weaken the 1.0 contract to "scripts are HR-first with documented extension seams" or expand `functions.yaml` into the actual metadata needed by generic scripts: source files, source sheets, source columns, output CSV paths, ID strategy, mapping CSV path, and rubric path. Acceptance criteria should then test only the claim the spec can support.

## MAJORs
M1: Coverage is advisory even though the phase claims a complete mapping.
- Where: spec.md §6.4 lines 199-201, §11 lines 271-277
- Why significant: Phase completion can pass with activities that have no accepted mapping because zero-accepted activities are only "auto-flagged" and `validate.py --function hr` is still expected to exit 0. That undercuts the purpose statement: a complete, reviewer-validated mapping of all 98 activities.
- Suggested fix: Make validation fail when an activity has zero `Accepted` mappings unless it has an explicit reviewed exception status/reason. If true zero-skill activities are allowed, add an exception field or separate coverage waiver artifact.

M2: Agent proposals can omit rationale, making the human review loop under-evidenced.
- Where: spec.md §2 lines 21-27, §5.3 lines 153-157, §11 lines 273-276
- Why significant: The LLM proposal pass is supposed to generate rubric scores and rationale, but the schema makes rationale optional for `Proposed`. That allows the most review-critical state to lack the evidence a human needs to accept/reject efficiently. It also shifts hidden work into manual review.
- Suggested fix: Require non-empty rationale for all agent-generated `Proposed`, `Accepted`, `Rejected`, and `NeedsReview` rows. If manual seed rows need a temporary blank state, use a separate `Draft` status or a plan-only migration step.

M3: Live LLM behavior is deferred too far for a phase whose core deliverable depends on proposals.
- Where: spec.md §2 lines 21-24, §4.2 lines 99-120, §9 lines 241-252, §10 lines 262-264
- Why significant: `propose_mappings.py` is central to the phase, but the spec leaves mock-vs-real testing and provider/model behavior to plan phase. Without a spec-level boundary, the build plan can accidentally expand into provider integration, prompt experimentation, cost estimation, and retry/error semantics all at once.
- Suggested fix: State the design boundary now: e.g., CI uses a deterministic fixture/mock; an optional live smoke run is manual, batch-limited, cost-estimated, and gated behind an explicit env var. Define the proposal output contract independent of provider choice.

M4: Acceptance criterion #5 is not objectively verifiable.
- Where: spec.md §7 lines 205-220, §11 lines 271-282
- Why significant: "reviewed with colleague at least once, feedback incorporated" is a soft process claim. It does not define what counts as feedback, what "incorporated" means, or what evidence closeout reviewers should inspect.
- Suggested fix: Require a dated colleague-review note in the readout or working file with feedback items and dispositions (`accepted`, `rejected`, `deferred`, `no action`). Criterion #5 should pass when every item has a disposition and any adopted changes are reflected in `mapping_hr.csv` or documented as rubric/readout updates.

M5: Export round-trip testing is underspecified and may imply reconstructing data not present in the workbook view.
- Where: spec.md §7 lines 209-220, §9 lines 241-247
- Why significant: The export workbook's first tab contains accepted skill names, mapping count, and core skill names; the Audit tab contains only Accepted and Rejected mappings. Proposed and NeedsReview rows are not exported, and Tab 1 uses names rather than IDs. A test that re-reads the workbook into an unchanged `mapping_hr.csv` view is therefore ambiguous and could either lose rows or require hidden metadata.
- Suggested fix: Clarify the round-trip scope. If the workbook is read-only output, test deterministic export content instead of reconstructing `mapping_hr.csv`. If re-import is intended, include stable IDs and all statuses in the Audit tab or define a separate importable review workbook schema.

## MINORs
m1: Exact row-count acceptance criteria are brittle without a source-version pin.
- Where: spec.md §9 lines 241-245, §11 lines 273-274
- Why minor: Exact `284` and `98` counts are good smoke tests for the current input files, but they become false failures if Lightcast/APQC ship a minor update or the user refreshes the source workbook.
- Suggested fix: Add a source manifest with workbook filename/version/date/hash and say exact counts apply to that pinned source version. Future source refreshes should update the manifest and expected counts deliberately.

m2: Relevance and centrality need more tie-breaker guidance for consistent review.
- Where: spec.md §6.1 lines 184-187, §6.2 lines 189-191
- Why minor: The rubric examples are directionally useful, but 98 activities times hundreds of skills will produce many borderline High/Med and Core/Supporting calls. Without tie-breakers, accepted mappings may reflect reviewer style more than a shared standard.
- Suggested fix: Add 3-5 negative and borderline examples, plus tie-breakers such as "High requires activity-level necessity, not just HR-domain association" and "Core should be limited to skills without which the named activity fails."

## NITs (optional, ungated)
n1: `NeedsReview` is described as colleague input or further investigation, but the colleague only sees static exports and is non-technical. Consider naming the responsible reviewer path explicitly in §6.3 or §7.

## Notes
The overall phase shape is sound: CSV canonical plus derived SQLite is a good fit for diffability and agent query efficiency, and the non-goals keep AI-augmentability and client deliverables out of the POC. The fixes above should tighten the spec enough that a build plan can be concrete without inventing core contracts during implementation.

## REVIEW HISTORY — Codex spec adversarial delta 2026-05-01 pass 2

# Codex spec adversarial delta review — hr-capabilities-skills-framework Phase 1.0
**Date:** 2026-05-01
**Pass:** 2 (delta)
**Verdict:** PASS
**Counts:** B0 M0 m0

## Pass-1 BLOCKER closure status
- B1: CLOSED — §5.1 lines 127-130 now declares deterministic `skill_id` generation, including normalization, hash length, uniqueness failure, and reserved `__`; §5.3 lines 147-150 defines deterministic `mapping_id` and separator enforcement; §10 lines 258-267 no longer defers the ID strategy.
- B2: CLOSED — §1 lines 11-15 and §5.4 lines 162-178 now describe future functions as requiring config plus named per-function script edits; §8 lines 224-235 names the supported config seams and script edit seams; §11 line 280 limits acceptance to README documentation of that contract.

## NEW findings (if any)
None.

## Notes
The amended sections are internally consistent across §1, §2, §5, §8, §10, and §11 for the scoped pass-2 questions. §8 line 229 still says new functions "just pass `--function finance`" in the function-aware script row, but the adjacent registry row, §5.4 note, extension-seam contract, and acceptance criterion all make clear that this is a runtime invocation hook after config and named script edits, not a config-only extension promise.
