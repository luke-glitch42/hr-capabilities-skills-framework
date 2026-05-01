# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-04-30 — Claude Code (Phase 1.0 Standard-tier `design → build` gate CLEARED at build-plan pass-2 PASS at `b2c3df7`; sub-state `plan-approved-pending-build`; ready for build execution next session)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` — 18-task TDD plan against amended spec, with Commit Preflight Protocol + state milestones (Tasks 1, 15, 17) + Task 18 closeout review dispatch. Carries pass-1 (BLOCK) + pass-2 (PASS) build-plan review records under §3 headings (durable per workspace policy). Spec at `phase-1.0-hr-mapping-poc/spec.md` is APPROVED dependency, not active subject.

## Active task

**Build execution.** Pre-build gates all clear. Next session: pick execution mode (subagent-driven via `superpowers:subagent-driven-development` OR inline via `superpowers:executing-plans`) and execute Task 1 (project scaffolding) onward.

## What was done this session (post-context-clear)

- Cold-start read: AGENTS.md → INDEX.md → state.md (prior) → `git log --oneline -5` → `resume-note-2026-04-30-post-pass2.md` → spec.md (amended) → intake-prompt.md REVIEW HISTORY blocks
- **Plan authored** via `superpowers:writing-plans` (17 tasks, ~2842 lines); deferred-finding dispositions: M1+M2+M3+M4+M5+m2 baked in, m1 deferred per resume-note table; committed as **`57552ad`** (single-scope HR)
- **Codex `build-plan-standard` pass-1** dispatched via stdin pattern; verdict **BLOCK** with M1+M2+M3 (m1 non-blocking); review record appended to plan.md
- **Pass-1 amendments adopted in-place:**
  - **M1** (commit preflight) → added "Commit Preflight Protocol" section before Task 1 (line 85+); declared as implicit Step 0 for every Commit step in the plan; documents BUNDLE_OK=1 carve-out for state/index milestone commits
  - **M2** (post-build transitions) → added Step 9 to Task 1 (state milestone `build-scaffolded`), Step 5 to Task 15 (`build-smoke-passing`), restructured Task 17 to actually author readout.md from template (Step 3) before state/index updates (Steps 4-6); added new Task 18 for Standard-tier closeout review dispatch via `build-closeout-standard` rubric, including pass-1 prompt authoring + stdin dispatch + amendment loop + lifecycle build → closeout transition
  - **M3** (strict-coverage stderr) → Task 8 implementation now writes failure line to `sys.stderr` with uncovered activity IDs in the message; tests assert `capsys.err` contains both the failure marker and a named uncovered activity_id; advisory `--coverage` asserts negative-stderr (NO failure line)
- Amendments + review prompt + stdout log committed as **`4fb6fcf`** (single-scope HR)
- Pass-2 delta-review prompt drafted at `phase-1.0-hr-mapping-poc/codex-prompt-build-plan-pass2-2026-04-30.md`
- **Codex pass-2 delta** dispatched; verdict **PASS** B0 M0 m0; M1+M2+M3+m1 all CLOSED; no new findings; sentinel `decision=pass,`
- Pass-2 review record + pass-2 prompt + stdout log + footer-fix committed as **`b2c3df7`** (single-scope HR, hook satisfied)
- This state.md rewritten; INDEX.md HR row updated next

## Next 3 concrete actions

1. User clears context (this session ends here) OR proceeds directly into build
2. New session cold-start: AGENTS.md → INDEX.md → this state.md → `git log --oneline -5` → `phase-1.0-hr-mapping-poc/plan.md` (read header + plan-phase-inputs table + Commit Preflight Protocol section + Task 1 onward); REVIEW HISTORY blocks at bottom of plan.md are durable record, not active reading required
3. Pick execution mode per `superpowers:writing-plans` Execution Handoff: **subagent-driven** (`superpowers:subagent-driven-development` — fresh subagent per task, two-stage review, fast iteration) OR **inline** (`superpowers:executing-plans` — batch with checkpoints). Then execute Task 1 (project scaffolding); state milestone commit at end of Task 1 transitions sub-state to `build-scaffolded`.

## Blockers / risks

- **Parallel-session staging contamination** still observed in workspace (many unrelated `M`/`??` rows in `git status`). Mitigation now codified at plan level via Commit Preflight Protocol (implicit Step 0 for every commit). Pre-commit hook (`.githooks/pre-commit`) is the safety net.
- **Source .xlsx files gitignored + locked by Excel** (~$ lockfiles still present); user should close Excel before any task that ingests real data (Task 4 CLI run; Task 6 propose pipeline). Synthetic xlsx fixture tests in conftest.py do NOT require real files. Tracked in spec §10 open items.
- **Live-LLM mode (Task 7)** requires `HR_MAPPING_LLM_MODE=live` + `ANTHROPIC_API_KEY` in env; CI default is fixture-mode (no env, no API call). Cost cap implicit in `--batch` parameter.

## Last commit

`b2c3df7` — review(hr-capabilities-skills-framework): Codex build-plan-standard pass-2 PASS
- Added: codex-prompt-build-plan-pass2-2026-04-30.md, codex-build-plan-pass2-stdout-2026-04-30.log
- Modified: plan.md (pass-2 review record appended; footer post-amendment sha filled in to `4fb6fcf`)
- Single-scope (hr-capabilities-skills-framework); no bundle override needed

Prior session-relevant commits:
- `4fb6fcf` — review(hr-capabilities-skills-framework): adopt Codex build-plan pass-1 amendments (M1+M2+M3)
- `57552ad` — docs(hr-capabilities-skills-framework): author phase-1.0 plan.md

## Role assignment

- Lead: Claude Code (plan authoring + amendments + review orchestration)
- Reviewer: Codex (pass-1 BLOCK + pass-2 PASS via `codex exec --full-auto -` stdin pattern)
