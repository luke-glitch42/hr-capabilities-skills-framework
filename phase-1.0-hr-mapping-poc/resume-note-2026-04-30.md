# Resume Note — hr-capabilities-skills-framework Phase 1.0

> **For:** the agent picking this up after context clear (likely Claude Code, possibly Codex if role-takeover)
> **Date:** 2026-04-30
> **Author of this note:** Claude Code (closing context)
> **Last commit:** `a98eeac` — phase 1.0 kickoff (brainstorm + spec committed)

---

## Cold-start path (read in this order)

1. `AGENTS.md` (workspace contract — already loaded via `CLAUDE.md`)
2. `projects/INDEX.md` — confirm `hr-capabilities-skills-framework` row, lifecycle=`intake`, flag=`active`, lead=Claude Code
3. `projects/hr-capabilities-skills-framework/state.md` — replaceable snapshot; reflects post-commit state
4. `projects/hr-capabilities-skills-framework/state-issues.md` — append-only log (slug-consolidation note + xlsx-lockfile risk)
5. `git log --oneline -5` — confirm `a98eeac` at HEAD; no other HR-project commits expected
6. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` — the artifact under review (12 sections)
7. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` — frozen brainstorm context for spec rationale
8. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-spec-review-prompt-2026-04-30.md` — the prompt to send Codex for adversarial review

---

## Where we are in the lifecycle

**Phase tier:** Standard (per `docs/rubrics/review-protocol.md` §12).
**Standard tier means:** dual review at intake gate (DONE — user-approved brainstorm), dual review at spec gate (NEXT — Codex adversarial review pending), standard review at build gate, dual review at closeout gate.

**Spec gate state:** user-reviewed, approved, committed. Codex adversarial pass is the missing half of the dual-spec-gate.

---

## Next action (literal first thing to do after cold-start read)

**Send the spec to Codex for adversarial review.**

The Codex prompt is pre-drafted at:
`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-spec-review-prompt-2026-04-30.md`

Recommended invocation (per `docs/decisions/2026-04-15-codex-plugin-review-workflow.md`):
- Plugin-first: `/codex:adversarial-review` — point at the spec + prompt file
- Terminal fallback (Windows bash workaround per memory `feedback_codex_stdin_blocker.md`):
  ```bash
  cat projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-spec-review-prompt-2026-04-30.md | codex exec --full-auto -
  ```
  Or use the PowerShell tool.

When Codex returns its review, **paste the verbatim output into the active working file** (`phase-1.0-hr-mapping-poc/intake-prompt.md` under a new `## REVIEW HISTORY — Codex spec adversarial 2026-MM-DD` heading) — plugin output is not durable until written there.

---

## After Codex review

1. **Triage findings** by severity (BLOCKER / MAJOR / MINOR / NIT) per `docs/rubrics/review-protocol.md` §3.
2. **Address inline** in spec.md: adopt / reject / defer with rationale.
3. **Re-request review** if any BLOCKER raised (Standard tier requires PASS verdict before advancing).
4. **Once Codex returns PASS:** invoke `superpowers:writing-plans` to author `phase-1.0-hr-mapping-poc/plan.md`.
5. Update `state.md` + `state-issues.md` + `projects/INDEX.md` Last-touched cell at each transition.

---

## Open items / risks (carry-over from spec §10)

- **Source xlsx files locked by Excel** (`~$*.xlsx` lockfiles present) — user should close Excel before any build phase
- **Source xlsx files gitignored** — agents need them out-of-band (located at `projects/hr-capabilities-skills-framework/*.xlsx` on disk; not committed)
- **Skill ID stability** — to be resolved during ingest implementation (use Lightcast internal ID if stable, else hash of name)
- **Cost cap on proposal pass** — 98 activities × candidate scoring at Opus rates non-trivial; default `--batch 10` for cost control

---

## Files to NOT touch yet

- `phase-1.0-hr-mapping-poc/plan.md` — does not exist; written by `superpowers:writing-plans` AFTER Codex review clears
- `phase-1.0-hr-mapping-poc/working-CLAUDE.md` — created at build start (post-plan)
- Any `scripts/`, `tests/`, `data/`, `outputs/` paths — implementation artifacts, post-plan

---

## Workspace discipline reminders

- **Single-scope commits.** Pre-commit hook (`.githooks/pre-commit`) aborts 2+ scope commits unless `BUNDLE_OK=1`. Read full `git status` (no `head`/`grep` truncation that could swallow `M`/`R` rows above the `??` block) before any commit.
- **Plan errata.** If executing a plan and a step turns out wrong but execution can continue, append to `## Errata` section at end of plan — don't silent-edit.
- **Filenames.** Preserve canonical filenames across handoffs; this resume note's filename is itself the canonical handoff artifact.

---

*Resume note authored by Claude Code, 2026-04-30. Context clear initiated by user immediately after this commit (`a98eeac`).*
