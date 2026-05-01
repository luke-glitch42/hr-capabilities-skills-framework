# Resume Note — hr-capabilities-skills-framework Phase 1.0 (post pass-2 PASS)

> **For:** the agent picking this up after context clear (default Claude Code; Codex via role-takeover if needed)
> **Date:** 2026-04-30
> **Author of this note:** Claude Code (closing post-pass-2 context)
> **Last commit at handoff:** `daea687` — `review(hr-capabilities-skills-framework): Codex spec adversarial pass 1 (BLOCK) + pass 2 (PASS)`
> **Supersedes:** `resume-note-2026-04-30.md` (now historical — pre-pass-2 handoff)

---

## State summary in one sentence

Standard-tier dual-spec-gate is **CLEARED** (pass 1 BLOCK → amendments at `d6a14e0` → pass 2 PASS at `daea687`); next action is plan authoring via `superpowers:writing-plans` against the amended `phase-1.0-hr-mapping-poc/spec.md`.

---

## Cold-start path (read in this order)

1. `AGENTS.md` (workspace contract — already loaded via `CLAUDE.md`)
2. `projects/INDEX.md` — confirm `hr-capabilities-skills-framework` row, lifecycle=`design`, flag=`active`, lead=Claude Code; last-touched note says "spec dual-gate CLEARED"
3. `projects/hr-capabilities-skills-framework/state.md` — replaceable snapshot; reflects post-pass-2 state
4. `projects/hr-capabilities-skills-framework/state-issues.md` — append-only log (parallel-session bundling-discipline incidents logged 2026-04-30)
5. `git log --oneline -5` — confirm `daea687` at HEAD; note `d6a14e0` (spec amendments) is one commit prior on HR scope
6. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` — the artifact you'll plan against; closing footer documents the dual-gate clear
7. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` — frozen brainstorm + REVIEW HISTORY (pass 1 + pass 2) — read both review blocks; pass-1 MAJORs/MINORs are your plan-phase inputs

---

## Where we are in the lifecycle

**Phase tier:** Standard (per `docs/rubrics/review-protocol.md` §12).
**Standard tier means:** dual review at intake gate (DONE), dual review at spec gate (DONE — pass 2 PASS), standard review at build gate (next), dual review at closeout gate.

**Current sub-state:** `spec-approved-pending-plan`. The next gate is `design → build` after plan is authored, plan-checked (Standard tier = standard review, single pass), and any plan-phase BLOCKERs cleared.

---

## Next action (literal first thing to do after cold-start read)

**Invoke `superpowers:writing-plans`** to author `phase-1.0-hr-mapping-poc/plan.md`.

### Plan-phase inputs to bring forward

The pass-1 review surfaced 5 MAJOR and 2 MINOR findings that were deliberately deferred from the spec amendment scope. The planner should consider each and either (a) bake into plan tasks, (b) explicitly defer with rationale in plan, or (c) flag back to spec for amendment if load-bearing.

| Tag | Topic | Spec sections | Plan disposition (suggested) |
|-----|-------|---------------|------------------------------|
| **M1** | Coverage advisory; activities with 0 Accepted mappings still pass `validate.py` | §6.4, §11 | Likely bake-in: add `--strict-coverage` flag or change validate to fail on 0-Accepted unless explicit exception |
| **M2** | Rationale optional on `Proposed`; agent can produce evidence-light proposals | §2, §5.3, §11 | Likely bake-in: require non-empty rationale on agent-generated rows; allow blank only for manual seed `Draft` status |
| **M3** | Live-LLM mock vs. real boundary deferred too far | §2, §4.2, §9, §10 | Likely bake-in: declare CI-uses-fixture, real-call-behind-env-var in plan; bound build-phase scope |
| **M4** | Acceptance criterion #5 ("colleague feedback incorporated") not objectively verifiable | §7, §11 | Likely bake-in: require dated colleague-review note with item-level dispositions in readout |
| **M5** | Export round-trip test ambiguous (workbook view ≠ full mapping_hr.csv) | §7, §9 | Likely bake-in: redefine round-trip as deterministic-export-content test, not CSV-reconstruction |
| **m1** | Exact 284/98 row counts brittle vs. source updates | §9, §11 | Optional: add source-manifest with file hash + version |
| **m2** | Relevance/Centrality tie-breakers absent | §6.1, §6.2 | Optional: add 3-5 borderline examples + tie-breaker rules in `data/rubric.md` |

If the planner finds any of M1-M5 is actually unbuildable without spec amendment, halt and surface — that's a signal the deferral was wrong.

### After plan is drafted

1. Codex `build-plan-standard` review (Standard tier = single review at plan gate, not dual). Prompt template: see `projects/token-limit-optimization/phase-2.9-effort-and-routing/codex-prompt-build-plan-pass1*` for a recent example pattern.
2. Address any BLOCK/MAJOR findings; re-review until PASS.
3. Update state.md + state-issues.md + INDEX.md last-touched cell.
4. Commit plan + review record together (single HR scope) or separately if cleaner.
5. Then `design → build` gate clears; build phase begins.

---

## Files to NOT touch yet

- `phase-1.0-hr-mapping-poc/working-CLAUDE.md` — created at build start, not plan-phase
- Any `scripts/`, `tests/`, `data/`, `outputs/` paths — implementation artifacts, post-plan-approval

---

## Workspace discipline reminders (cold-start critical)

- **Parallel-session caution.** This session encountered two parallel-session staging contamination events (logged in state-issues.md). Before ANY `git add`/`git commit`, run full `git status` and read every `M`/`R`/`RM`/`A` row above the `??` block — never `head`/`grep`-truncate. Pre-commit hook (`.githooks/pre-commit`) is the safety net but defense-in-depth means you read first.
- **Single-scope commits.** Pre-commit hook aborts 2+ scope commits unless `BUNDLE_OK=1`. Plan authoring + review record = single HR scope, no override needed.
- **Plan errata.** If executing a plan and a step turns out wrong but execution can continue, append to `## Errata` section at end of plan — don't silent-edit.
- **Codex invocation.** Per memory `feedback_codex_stdin_blocker.md`: use `cat prompt.md | codex exec --full-auto -` (stdin pattern), NOT `codex exec "prompt"` which hangs >50% via Claude Bash on Windows. PowerShell tool is the alternate fallback.
- **Filenames.** Preserve canonical filenames across handoffs; this resume note's filename is the canonical handoff artifact for the post-pass-2 → plan-phase transition.

---

## Open items / risks (carry-over from spec §10)

- Source xlsx files locked by Excel (`~$*.xlsx` lockfiles present) — user should close Excel before any build phase
- Source xlsx files gitignored — agents need them out-of-band
- Pass-1 deferred MAJORs/MINORs — surface in plan-phase per table above
- Cost cap on proposal pass — 98 activities × candidate scoring at Opus rates non-trivial; default `--batch 10` for cost control (M3 may tighten this further in plan)

---

*Resume note authored by Claude Code, 2026-04-30, immediately after pass-2 PASS verdict committed at `daea687`. Context clear initiated by user immediately after the `daea687`-equivalent commit that lands this note.*
