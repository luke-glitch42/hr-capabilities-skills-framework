# state-issues — hr-capabilities-skills-framework

> Append-only log of issues, blockers, deviations, and notable decisions. Newest at top.

---

## 2026-04-30 — Spec gate cleared; parallel-session bundling-discipline incidents

- **Standard-tier dual-spec-gate CLEARED.** Codex pass 1 = BLOCK B2 M5 m2 → amendments at `d6a14e0` → pass 2 (delta) = PASS B0 M0 m0 at `daea687`. Both BLOCKERs (B1 stable skill_id strategy, B2 overstated config-only modularity) CLOSED. Pass-1 MAJORs/MINORs deferred to plan-phase per pass-1-author intent.
- **Parallel-session staging contamination — incident #1.** Mid-session, Codex's pass-1 verbatim review (HR scope, intake-prompt.md) was bundled by a parallel session into commit `adf36fd` titled `docs(2.9): design: spec-approved CLEAR at pass-2 PASS B0/M0/m0` — 9 files spanning 3+ scopes (token-limit-optimization 2.9, git-worktree-integration, hr-capabilities, projects/INDEX.md). The parallel session subsequently rewrote history (`adf36fd` → `47b7db7`) cleanly stripping HR contamination. My pass-1 review was re-committed properly at `daea687`.
- **Parallel-session staging contamination — incident #2.** Just before my `d6a14e0` commit, three `A` rows for `git-worktree-integration` (and `docs/superpowers/specs/2026-04-30-git-worktree-integration-design.md`) appeared pre-staged from a parallel session. Unstaged before my commit; commit went through clean.
- **Pattern note for future sessions.** When parallel sessions are active, always read full `git status` before any `git add`/`git commit`; never rely on `head`/`grep`-truncated views. The bundling-detection pre-commit hook (`.githooks/pre-commit`) is the safety net; it correctly held the line both times.

- **Slug consolidation:** Two parallel directories existed (`projects/hr-skills-framework/` and `projects/hr-capabilities-skills-framework/`). Migrated to canonical `hr-capabilities-skills-framework/` per Q1/O1 of brainstorm. Stale dir removed.
- **Source .xlsx files untracked + Excel lockfiles present** (`~$*.xlsx`). User should close Excel before build phase to avoid ingest failures. Tracked in spec §10 open items.
- **No commits yet.** All artifacts (intake-prompt, spec, state, INDEX update) uncommitted; awaiting user spec review before committing.
