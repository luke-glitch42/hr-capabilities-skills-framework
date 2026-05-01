# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-04-30 — Claude Code (Phase 1.0 Standard-tier dual-spec-gate CLEARED at pass-2 PASS B0/M0/m0; spec advances to `spec-approved-pending-plan`; ready for plan authoring next session)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` — frozen brainstorm Q1-Q5 + design D1-D10 (user-approved 2026-04-30); now also carries Codex pass-1 + pass-2 review history under `## REVIEW HISTORY` headings (durable record per workspace policy)

## Active task

**Plan authoring.** Pre-plan gates all clear. Next session: invoke `superpowers:writing-plans` to author `phase-1.0-hr-mapping-poc/plan.md` against the amended spec.

## What was done this session (post-context-clear)

- Cold-start read: AGENTS.md → INDEX.md → state.md → state-issues.md → resume-note-2026-04-30.md → spec.md → intake-prompt.md → codex-spec-review-prompt-2026-04-30.md
- **Codex spec adversarial pass 1** dispatched via stdin pattern (`cat prompt.md | codex exec --full-auto -`); verdict **BLOCK** B2 M5 m2; verbatim review appended to intake-prompt.md
- **Pass-1 amendments adopted** as smallest fit clearing both BLOCKERs:
  - **B1** (deferred skill_id strategy) → §5.1 now declares deterministic strategy: `lc_<lightcast_internal_id>` when present, else `lc_<sha256_12(normalized_skill_name | category)>`; uniqueness enforced; `__` reserved for `mapping_id` separator. §5.3 `mapping_id` now guards against `__` in components. §10 item 1 removed.
  - **B2** (overstated config-only modularity) → §1, §5.4, §8, §11 #7 all weakened to "documented extension seams + minimal per-function code"; new §8 "Extension-seam contract (1.0)" paragraph names the seams in `ingest_xlsx.py` and `propose_mappings.py`.
  - MAJORs (M1-M5) and MINORs (m1, m2) deliberately deferred per pass-1-author intent — defer-acceptable per `review-protocol.md` §3.
- Amendments committed as **`d6a14e0`** (single-scope, hook satisfied)
- Pass-2 delta-review prompt drafted at `phase-1.0-hr-mapping-poc/codex-spec-review-prompt-pass2-2026-04-30.md`
- **Codex spec adversarial pass 2 (delta)** dispatched; verdict **PASS** B0 M0 m0; B1 + B2 both CLOSED; no new findings
- Pass-1 + pass-2 review records + pass-2 prompt artifact committed as **`daea687`** (single-scope, hook satisfied)
- Spec footer refreshed; INDEX.md HR row updated; this state.md rewritten; state-issues.md appended (parallel-session bundling-discipline incident logged)
- Resume note authored at `phase-1.0-hr-mapping-poc/resume-note-2026-04-30-post-pass2.md` for next-session plan-authoring handoff

## Next 3 concrete actions

1. User clears context (this session ends here)
2. New session cold-start: AGENTS.md → INDEX.md → this state.md → `git log --oneline -5` → `resume-note-2026-04-30-post-pass2.md` (current handoff) → spec.md (amended) → intake-prompt.md REVIEW HISTORY blocks
3. Invoke `superpowers:writing-plans` against `phase-1.0-hr-mapping-poc/spec.md`. Surface deferred MAJORs (M1 coverage-as-build-gate, M2 rationale-required-on-Proposed, M3 mock-vs-real LLM boundary, M4 colleague-review evidence, M5 export round-trip ambiguity) as plan inputs — planner may adopt or defer with rationale per `review-protocol.md`.

## Blockers / risks

- **Parallel-session staging contamination** observed twice this session — see state-issues.md. Mitigation: read full `git status` before any commit-class action; pre-commit hook caught both attempts.
- **Source .xlsx files gitignored + locked by Excel** (~$ lockfiles still present); user should close Excel before any build phase. Tracked in spec §10 open items.
- **Pass-1 MAJORs/MINORs deferred** — surface in plan-phase per (3) above. If planner believes any is actually load-bearing for a coherent plan, escalate before plan commit.

## Last commit

`daea687` — review(hr-capabilities-skills-framework): Codex spec adversarial pass 1 (BLOCK) + pass 2 (PASS)
- Added: codex-spec-review-prompt-pass2-2026-04-30.md
- Modified: intake-prompt.md (pass-1 + pass-2 review records appended)
- Single-scope (hr-capabilities-skills-framework); no bundle override needed

Prior session-relevant commit: `d6a14e0` — review(hr-capabilities-skills-framework): adopt Codex pass-1 B1+B2 spec amendments (spec.md only)

## Role assignment

- Lead: Claude Code (planning + spec amendments + review orchestration)
- Reviewer: Codex (pass-1 BLOCK + pass-2 PASS via `codex exec --full-auto -` stdin pattern)
