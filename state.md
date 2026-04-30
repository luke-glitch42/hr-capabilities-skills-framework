# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-04-30 — Claude Code (kickoff committed at `a98eeac`; resume note + Codex review prompt drafted; awaiting context clear, then Codex adversarial review per Standard-tier dual-spec-gate)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` — frozen brainstorm Q1-Q5 + design D1-D10 (user-approved 2026-04-30); will receive Codex review output under `## REVIEW HISTORY` heading per workspace policy

## Active task

Codex adversarial review of `phase-1.0-hr-mapping-poc/spec.md` per Standard-tier dual-spec-gate. Prompt is pre-drafted at `phase-1.0-hr-mapping-poc/codex-spec-review-prompt-2026-04-30.md`. After Codex returns PASS, invoke `superpowers:writing-plans` for implementation plan.

## What was done this session

- 2026-04-30 — Project kickoff via prompt at `projects/hr-skills-framework/hr-skills-framework_prompt-working file.md`
- Migrated stale `projects/hr-skills-framework/` directory into canonical `projects/hr-capabilities-skills-framework/` (deleted twice — directory resurrected once during session, possibly editor-cache write-back; final delete confirmed clean)
- Brainstorm Q1-Q5 in working file (locus per user instruction):
  - Q1: Tier = **Standard**
  - Q2: Mapper model = **C (Hybrid)** — agent proposes, human reviews
  - Q3: Colleague access = **A (Read-only via .xlsx exports)**; non-technical
  - Q4: Data layer = **C (Hybrid: CSV-source + derived SQLite)**; .xlsx files gitignored; per-function mapping CSVs
  - Q5: Rubric dimensions = **Relevance + Centrality + Status + free-text rationale**; Confidence and AI-augmentability deferred
- Design D1-D10 presented and user-approved
- Spec drafted at `phase-1.0-hr-mapping-poc/spec.md` (12 sections); user-reviewed and approved
- Self-review fixes applied (3): N=5 default in §2 goal #2, `test_functions_yaml.py` added to §4.1, acceptance criterion #3 tightened to per-status rationale rule
- `.gitignore` added: source xlsx + Excel lockfiles + outputs/ + sqlite (per spec §3/§10)
- State files created; INDEX.md updated; **kickoff committed at `a98eeac`** with `BUNDLE_OK=1` (project + workspace-root scopes deliberate)
- Resume note authored at `phase-1.0-hr-mapping-poc/resume-note-2026-04-30.md` for context-clear handoff
- Codex adversarial review prompt drafted at `phase-1.0-hr-mapping-poc/codex-spec-review-prompt-2026-04-30.md`

## Next 3 concrete actions

1. User clears context (this session ends here)
2. New session: cold-start per AGENTS.md → INDEX.md → this state.md → `git log --oneline -5` → resume note → Codex review prompt
3. Invoke Codex with the pre-drafted prompt; paste verbatim review into `intake-prompt.md` under `## REVIEW HISTORY — Codex spec adversarial 2026-MM-DD pass 1`; commit; address any BLOCK/MAJOR findings inline in spec.md; re-review until PASS; then `superpowers:writing-plans`

## Blockers / risks

- None blocking the next-session Codex review step
- Source .xlsx files are gitignored + currently locked by Excel (~$ lockfiles present); user should close Excel before any future build phase to avoid ingest failures (flagged as §10 open item in spec)
- Stale `projects/hr-skills-framework/` directory has been removed twice in this session; if it reappears, it's likely an editor cache writing back to original path — delete it again, do not re-migrate

## Last commit

`a98eeac` — feat(hr-capabilities-skills-framework): phase 1.0 kickoff — brainstorm + spec
- Added: intake-prompt.md, spec.md, state.md, state-issues.md, .gitignore
- Modified: projects/INDEX.md (single-line addition)
- Bundled scopes: project + workspace-root; `BUNDLE_OK=1` deliberate

(Resume note + Codex review prompt are uncommitted as of this state write — they'll be committed in a follow-up project-scoped commit before context clear.)

## Role assignment

- Lead: Claude Code (planning + spec drafting)
- Reviewer (pending): Codex (adversarial review per Standard tier dual-spec-gate)
