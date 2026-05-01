# Resume Note — HR Capabilities Skills Framework Phase 1.0
**Date:** 2026-05-01
**Clearing reason:** Workspace hardening session complete; starting clean for build execution.

---

## What happened this session

1. **Post-mortem committed** (`8dd3c8b` on main) — HR POC scope-drift analysis with 5 workspace hardening proposals; user endorsed all.
2. **Deliverable-first-intake project completed** — Micro-tier phase, Codex PASS, merged to main. 5 hardening edits now live:
   - `templates/intake-priority-question.md` — deliverable priority is 2nd intake question from now on
   - `docs/rubrics/review-protocol.md §12` — T0/T1/T2 AC tiers with closure rules
   - `AGENTS.md` Work locus + step 2 — dual-field deliverable/build status contract
   - `templates/post-project-readout/READOUT.md` — `## Deliverable Status` section
   - `AGENTS.md` Coding conduct rule 7 — guard-the-deliverable orchestrator duty

## HR project state entering this session

- **Lifecycle:** `design → build` gate CLEARED; sub-state `plan-approved-pending-build`
- **Worktree:** `main` (no separate worktree for this project)
- **Plan:** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` — 18-task TDD plan; Commit Preflight Protocol at top (implicit Step 0 for every commit); review records at bottom
- **Last build commit:** `b2c3df7` (pass-2 build-plan PASS)
- **State file:** `projects/hr-capabilities-skills-framework/state.md`

## T0 deliverable (apply new hardening rule 7)

**T0:** `outputs/apqc_hr_with_mappings.xlsx` — a workbook with real Accepted APQC↔Lightcast mappings that can be walked through with the colleague.

**Hard deadline:** Tue 2026-05-05 colleague meeting.

**Orchestrator guard duty (AGENTS.md rule 7):** At every state milestone AND every 3-5 tasks, answer: *"Has the T0 xlsx advanced since the last checkpoint?"* If no, next task is the smallest T0-advancing step regardless of plan order.

**Excel is now closed** — source `.xlsx` files are unlocked. Real ingest (Task 4) can run against the actual files.

## Entry point for next session

Cold-start: `AGENTS.md` → `projects/INDEX.md` → `projects/hr-capabilities-skills-framework/state.md` → `plan.md` header + Commit Preflight Protocol + Task 1.

**Execution mode decision (pick before Task 1):**
- **Subagent-driven** (`superpowers:subagent-driven-development`) — fresh subagent per task, two-stage review, faster iteration. Orchestrator must inject T0 guard context into each subagent briefing.
- **Inline** (`superpowers:executing-plans`) — orchestrator runs all tasks directly with checkpoints.

**Recommendation:** Subagent-driven. Tasks 1–4 build the pipeline; Task 4 CLI run produces real CSVs. After Task 4, orchestrator checks T0 status (CSVs exist but xlsx still empty — T0 NOT MET, so Task 5 advances schema/validation, but the *next* T0-advancing step is Task 6 propose_mappings). Guard this checkpoint.

## Blockers resolved

- Excel lockfiles (`~$*.xlsx`) — user confirmed Excel is now closed. Ingest should proceed.
- `~$` lockfiles may still exist on disk from the prior session — `ingest_xlsx.py` should detect and error with a clear message (plan Task 3/4 handles this).
