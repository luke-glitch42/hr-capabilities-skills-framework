You are performing a pass-1 standard review per rubric `build-plan-standard` for the claude-workspace repo at C:\Users\lukem\Desktop\claude-workspace.

**Project slug:** hr-capabilities-skills-framework
**Phase:** 1.0 — hr-mapping-poc
**Tier:** Standard (per `phase-1.0-hr-mapping-poc/intake-prompt.md` `**Tier:**` frontmatter; confirm at intake-prompt top before proceeding)
**Gate:** `design → build` (review subject = `plan.md`; spec passed dual-spec-gate pass-2 PASS at commit `daea687`)
**Scope:** full pass-1
**Mode:** standard
**Reviewer identity:** Codex
**Lead:** Claude Code

## Critical scoping discipline (per review-protocol.md §12)

Review subject = `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` only. Spec is an APPROVED dependency (referenced artifact, not subject artifact) — do not re-review the spec. Do NOT drill adjacent sections unless a finding requires it. Do NOT recommend operationalization beyond what the plan explicitly declares. **Standard tier = 1 standard review per build-plan gate (not dual).** Findings categorized BLOCKER / MAJOR / minor; gate decision is `pass | block`. Block on any unaddressed BLOCKER or MAJOR.

## Files to read

Primary subject:
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md`

Spec dependency (referenced, not reviewed — frozen at pass-2 PASS, commit `daea687`):
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md`

Supporting context (for cross-checks; not subjects of this review):
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` (frozen Q1-Q5 + D1-D10 + REVIEW HISTORY pass-1 + pass-2 blocks; the pass-1 MAJORs M1-M5 + minors m1-m2 are the deferred-finding inputs the plan claims to bake in or defer)
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/resume-note-2026-04-30-post-pass2.md` (canonical handoff for plan-phase; contains the M1-M5 + m1-m2 disposition table the plan operationalizes)
- `projects/hr-capabilities-skills-framework/state.md` (current state — should reflect plan drafted, build-plan pass-1 review pending)
- `projects/INDEX.md` (HR row — last-touched should reference plan committed)
- `projects/hr-capabilities-skills-framework/.gitignore` (confirms `*.xlsx`, `data/*.sqlite`, `outputs/` gitignored — referenced by plan Task 1)

Workspace contracts (for cross-contract surface verification):
- `docs/project-lifecycle.md` (`design → build` gate definition)
- `docs/rubrics/review-protocol.md` §3 (output contract), §11 (reviewer-side verification), §12 (tier scaling — Standard = 1 standard review per build-plan gate)
- `docs/rubrics/build-plan-standard.md` (this rubric — focus areas 1-10 + severity labels)
- `docs/rubrics/build-closeout-standard.md` (verify it is the rubric the plan's Task 17 closeout dispatch will cite, not the non-existent `closeout-review-standard`)
- `AGENTS.md` coding conduct rule 5 (single-scope commit hook) at lines 124-128
- `.githooks/pre-commit` (scope-group definitions; verify plan's commit points fall within `project:hr-capabilities-skills-framework` scope or correctly justify BUNDLE_OK=1)

## Apply focus areas (1) through (10) per `build-plan-standard.md`

1. **Spec-plan alignment.** Cross-check spec §1-12 against plan Tasks 1-17. Specifically:
   (a) every spec §11 acceptance criterion (12 items) maps to at least one plan task verification step OR is explicitly flagged in the plan as "awaiting real-data ingest" / "awaiting colleague session" with justification — list any unmapped criterion as MAJOR;
   (b) spec §4 architecture (5 scripts: `ingest_xlsx.py`, `propose_mappings.py`, `validate.py`, `export_workbook.py`, `build_index.py`) appears in plan as separate tasks with file paths matching spec exactly;
   (c) spec §5.1 deterministic skill_id strategy (`lc_<lightcast_internal_id>` else `lc_<sha256_12(normalized_name|category)>`) is operationalized in plan's `derive_skill_id` (Task 2) — including the `__` reservation guard for mapping_id components per spec §5.3;
   (d) spec §6 rubric (Relevance + Centrality with tie-breakers per m2 disposition) appears in plan Task 1 as `data/rubric.md` with the 3 borderline examples explicitly authored;
   (e) spec §7 output (Tab 1 HCM Activities with cols F/G/H, Tab 2 Rubric, Tab 3 Audit limited to Accepted+Rejected) is covered by plan Tasks 10-11 with column-header assertions in tests;
   (f) spec §8 modularity hooks (named extension seams in `ingest_xlsx.py` and `propose_mappings.py`) are covered by Task 3 (`ingest_lightcast_hr`, `ingest_apqc_hcm`) and Task 6 propose-pipeline seams;
   (g) spec §9 testing strategy (8 tests enumerated) maps to plan tasks — verify all 8 are present;
   (h) spec §10 open items (xlsx locked by Excel; xlsx gitignored) are surfaced in plan as halt-triggers or operator-action callouts.

2. **Plan-phase deferred-findings dispositions** (HR-specific — verify each M1-M5 + m1-m2 was operationalized as the plan claims):
   (a) **M1** (coverage advisory; activities with 0 Accepted mappings still pass `validate.py`) — plan claims Task 8 adds `--strict-coverage` flag. Verify: (i) `--strict-coverage` flag is declared with exact CLI signature, (ii) failure-mode behavior (exit code, stderr message) is tested with executable assertions, (iii) the flag's default state is declared (likely off by default, opt-in for CI/build-gate usage).
   (b) **M2** (rationale optional on `Proposed`; agent can produce evidence-light proposals) — plan claims Task 5 schema validator enforces non-empty rationale on agent rows via `proposed_by` prefix (`agent:` vs `human:`) — NOT a new `Draft` status. Verify: (i) the prefix discipline is declared as constants (`AGENT_PROPOSER_PREFIX`, `HUMAN_PROPOSER_PREFIX`), (ii) validator failure-mode is tested with executable assertion (agent row with empty rationale → validator errors out), (iii) the manual-seed Draft case has its own carve-out OR is folded into the `human:` prefix lane with rationale-optional behavior, (iv) the choice to NOT introduce a new `Draft` status enum is internally consistent with spec §2 status set.
   (c) **M3** (live-LLM mock vs. real boundary) — plan claims `HR_MAPPING_LLM_MODE` env var (fixture default, live behind flag) — Tasks 6 & 7 split. Verify: (i) the env-var name and accepted values are declared exactly once and consistent across Tasks 6 and 7, (ii) Task 6 fixture-mode test runs without any anthropic SDK import at import-time (lazy import in live-mode-only branch), (iii) Task 7 live-mode boundary has its own test that DOES NOT execute against real Anthropic API in CI (test uses mock or `monkeypatch` of `_anthropic_client`), (iv) the cost-cap concern from spec §10 (98 activities × candidate scoring) is bounded — `--batch` parameter or equivalent is declared, (v) CI default is fixture (no env-var or env-var unset → fixture path).
   (d) **M4** (acceptance criterion #5 "colleague feedback incorporated" not objectively verifiable) — plan claims Task 14 templates with required sections. Verify: (i) `colleague-review-template.md` declares dated note + item-level dispositions (per-row Accepted/Rejected/Modified with reviewer initials), (ii) `readout-template.md` includes a "Colleague Review" section that REQUIRES the dated note as evidence (acceptance gate, not optional), (iii) the existing spec §11 #5 wording is reconciled with the new template requirements (no semantic drift).
   (e) **M5** (export round-trip test ambiguous; workbook view ≠ full mapping_hr.csv) — plan claims Task 12 deterministic-export-content test replacing CSV-reconstruction round-trip. Verify: (i) Task 12 declares the projection rule explicitly (e.g., Tab 1 col F = sorted comma-joined Accepted skill names per activity_id), (ii) the Audit tab restriction (status ∈ {Accepted, Rejected}, exact subset) is asserted, (iii) the test is deterministic given fixed inputs (no nondeterministic ordering, no timestamp leakage).
   (f) **m2** (relevance/centrality tie-breakers) — plan claims rubric.md with 3 borderline examples. Verify: (i) Task 1 produces `data/rubric.md` with at least 3 borderline examples + tie-breaker rules, (ii) the rubric is referenced by Task 6 propose pipeline (so the LLM prompt or scoring rule can use it), or the plan explicitly defers rubric-driven scoring with rationale.
   (g) **m1** (exact 284/98 row counts brittle) — plan claims DEFER (POC-scope). Verify: (i) the deferral is declared explicitly with rationale, (ii) any test that asserts on real-xlsx counts is gated as smoke-only (not in CI gating path) OR uses synthetic xlsx with small known counts (4 HR / 3 L4 per the synthetic-fixture pattern in conftest), (iii) the deferral is internally consistent — no other task implicitly depends on the 284/98 figures.
   (h) Findings the plan SHOULD have surfaced but did not — if your reading of the spec/intake reveals a load-bearing concern not addressed in the plan that was not in the original M1-M5/m1-m2 list, flag it (the resume-note's instruction to the planner: "if any of M1-M5 is actually unbuildable without spec amendment, halt and surface — that's a signal the deferral was wrong").

3. **Plan completeness.** For each Task 1-17, verify presence of: (a) file paths (Create/Modify), (b) exact bash/pytest commands (not pseudocode), (c) expected outputs (PASS/FAIL with assertion text), (d) commit point declaration. Flag any task missing any of these fields.

4. **No-placeholder scan.** Run `grep -nE "TBD|TODO|fill in|implement later|similar to Task|see spec for details|<.*>" projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` — assess each match. Placeholders in executable bash/pytest commands or expected-output assertions = BLOCKER. Placeholders in commit messages or operator-action markers = minor (not blocker). Pseudocode in code blocks where the task says "implement X" without showing X = MAJOR.

5. **Test strategy / TDD discipline.** Plan declares TDD per workspace `superpowers:test-driven-development` standing default. Verify each task with a test step follows: (1) Write failing test, (2) Run to confirm fail with named-expected error, (3) Implement minimal code, (4) Run to confirm pass, (5) Commit. Flag tasks that skip a step. Special focus: Task 12 (deterministic-export test) and Task 15 (E2E pipeline smoke) must have executable assertions, not narrative descriptions.

6. **Dependency ordering.** Verify Task ordering: 1 (scaffolding) → 2 (common utilities + schema constants) → 3 (ingest filter logic) → 4 (ingest CLI) → 5 (mapping schema validator) → 6 (propose core, fixture-mode) → 7 (propose live-mode boundary) → 8 (coverage validator) → 9 (rubric completeness validator) → 10 (export Tab 1) → 11 (export Tabs 2-3) → 12 (deterministic-export test) → 13 (build_index SQLite smoke) → 14 (templates) → 15 (E2E smoke) → 16 (README finalize) → 17 (validation gate). Flag any task that imports or asserts on a symbol not yet introduced.

7. **Commit atomicity.** AGENTS.md lines 124-128 mandate single-scope commits enforced by `.githooks/pre-commit`. Plan should commit each task within `project:hr-capabilities-skills-framework` scope. Verify each task's commit point declares files within that single scope. Flag any commit that bundles workspace-root, docs, infra, or other-project files without explicit BUNDLE_OK=1 + justification. Per memory `feedback_commit_bundling_hook.md`: every commit point should reference the staging-verification step (`git status --short` read in full, no `head`/`grep` truncation that may swallow `M`/`R`/`RM` rows above the `??` block).

8. **Cross-contract impact (fault-model).** Verify: (a) plan does NOT touch AGENTS.md, `docs/`, `.infra/`, or any other project's files, (b) plan does NOT modify the workspace pre-commit hook or scope-group definitions, (c) plan does NOT introduce new top-level workspace directories outside `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/`, (d) plan does NOT pre-author any external system writes (Anthropic API calls in CI default path, GitHub remote pushes, etc.).

9. **Execution-mode appropriateness (fault-model).** writing-plans skill offers Subagent-Driven vs. Inline Execution at handoff. Verify: (a) the plan does NOT pre-commit to one execution mode (the choice belongs to the executing session), OR if it does, the rationale is sound and the tasks are tagged accordingly (`[lead]` / `[delegable]`), (b) Codex invocation in any closeout dispatch (Task 17 or readout) correctly uses the stdin pattern per memory `feedback_codex_stdin_blocker.md` (`cat prompt.md | codex exec --full-auto -`), (c) the live-mode LLM call (Task 7) is not gated behind a subagent — it should be runnable in any execution mode.

10. **Post-build state updates (fault-model).** Verify plan includes: (a) state.md transitions at material milestones (e.g., Task 1 commit → `build-scaffolded`; Task 15 PASS → `build-smoke-passing`; Task 17 PASS → `build-complete`), (b) `projects/INDEX.md` HR row last-touched updates at the same milestones, (c) `readout.md` authoring step (Task 14 produces the template; readout is then filled at build-complete or in a separate closeout phase — verify which), (d) closeout review dispatch step (Task 17 or a follow-up) cites rubric **`build-closeout-standard`** (NOT the non-existent `closeout-review-standard`), (e) state transition to closeout at build-complete + plan errata convention noted (append to `## Errata` section per AGENTS.md, do not silent-edit). Missing any = MAJOR.

## Reviewer-side verification (per review-protocol.md §11)

For any finding, cite file:line evidence. Do not rely on plan's self-claim — read the cited files directly. Required pre-application checks (1-6):

1. Heading format compliance (the heading you append must match §3 exactly).
2. Subject-rubric fit (`build-plan-standard` is appropriate for a plan.md at the `design → build` gate per `docs/project-lifecycle.md`).
3. Subject-components completeness (plan.md is the only primary subject; spec.md is APPROVED dependency, not subject; supporting context disclosed but not reviewed).
4. Content-class clearance (`internal` per `docs/operating-policies/data-classification.md`; Codex Class 2 default per `docs/operating-policies/client-data-boundary.md`). Note: source xlsx files contain colleague-name fragments in raw form but are gitignored and not under review here.
5. Auxiliary-checklist disclosure (`none` for this review).
6. Suspension-pattern N/A (no suspension declared).

## Required output

Append your pass-1 review to the bottom of `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` under this exact heading per protocol §3:

```
# 2026-04-30 — Codex Review [standard] [full] [rubric: build-plan-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md]: hr-capabilities-skills-framework
```

Required body fields per §3 output contract:
- `**Subject components:**` — list plan.md as the only primary subject; spec.md cited as approved dependency; supporting context cited but not reviewed.
- `**Content-class clearance:**` — `internal`; note any boundary considerations.
- `**Auxiliary checklist:**` — `none`.
- `**Pass:**` `1` (full).

Body structure:
1. **Decision:** `pass` or `block`.
2. **Findings (if block):** numbered B1, B2, ... for BLOCKER; M1, M2, ... for MAJOR; m1, m2, ... for minor. Each finding: 1-line statement + file:line evidence + suggested resolution.
3. **Strengths (if any):** brief — what the plan did well, so lead doesn't accidentally regress on those during finding adoption.
4. **Overall assessment:** 2-3 sentences.
5. **Sentinel (last line, exactly):** `decision=pass,` or `decision=block,` (lowercase, with trailing comma — used by the dispatcher's monitor).

If the plan substantively meets the rubric and any minor issues do not warrant blocking gate transition, return `pass` and document any minor items under a `**Minor (non-blocking):**` heading rather than blocking.
