# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-04-30 — Claude Code (intake brainstorm complete; spec drafted; awaiting user spec review then Codex adversarial review per Standard tier)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` — frozen brainstorm Q1-Q5 + design D1-D10 (user-approved 2026-04-30)

## Active task

User review of `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md`. Then Codex adversarial review (spec dual-review per Standard tier per `docs/rubrics/review-protocol.md` §12). Then `superpowers:writing-plans` for implementation plan.

## What was done this session

- 2026-04-30 — Project kickoff via prompt at `projects/hr-skills-framework/hr-skills-framework_prompt-working file.md`
- Migrated stale `projects/hr-skills-framework/` directory into canonical `projects/hr-capabilities-skills-framework/` (data .xlsx files were already there; populated working file moved over; stale dir removed)
- Brainstorm Q1-Q5 in working file (locus per user instruction):
  - Q1: Tier = **Standard**
  - Q2: Mapper model = **C (Hybrid)** — agent proposes, human reviews
  - Q3: Colleague access = **A (Read-only via .xlsx exports)**; non-technical
  - Q4: Data layer = **C (Hybrid: CSV-source + derived SQLite)**; .xlsx files gitignored; per-function mapping CSVs
  - Q5: Rubric dimensions = **Relevance + Centrality + Status + free-text rationale**; Confidence and AI-augmentability deferred
- Design D1-D10 presented and user-approved
- Working file moved to canonical name `phase-1.0-hr-mapping-poc/intake-prompt.md`
- Spec drafted at `phase-1.0-hr-mapping-poc/spec.md` (12 sections, including acceptance criteria)
- State files created; INDEX.md updated

## Next 3 concrete actions

1. User reviews `phase-1.0-hr-mapping-poc/spec.md` and either approves or requests changes
2. After user approval: send spec to Codex for adversarial review (per Standard-tier dual-spec-gate; per memory feedback `feedback_design_review_gate.md`)
3. After Codex review clears: invoke `superpowers:writing-plans` to author `phase-1.0-hr-mapping-poc/plan.md`

## Blockers / risks

- None blocking the user-review step
- Source .xlsx files are currently untracked and locked by Excel (~$ lockfiles present); user should close Excel before build begins to avoid ingest failures (flagged as §10 open item in spec)

## Last commit

None — no commits made this session. User has not requested a commit. All artifacts are uncommitted; user can review before committing.

## Role assignment

- Lead: Claude Code (planning + spec drafting)
- Reviewer (pending): User (spec content review), then Codex (adversarial review per Standard tier)
