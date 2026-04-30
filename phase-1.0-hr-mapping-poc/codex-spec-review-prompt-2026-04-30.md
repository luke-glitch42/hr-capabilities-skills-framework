# Codex Adversarial Spec Review — hr-capabilities-skills-framework Phase 1.0

> **Purpose:** Standard-tier dual-spec-gate adversarial review per `docs/rubrics/review-protocol.md` §12 and `docs/rubrics/design-spec-adversarial.md`.
> **Reviewer:** Codex
> **Author of artifact under review:** Claude Code
> **Spec under review:** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md`
> **Brainstorm context:** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md`
> **Tier:** Standard
> **Date drafted:** 2026-04-30

---

## Instructions for Codex

You are conducting an **adversarial review** of the Phase 1.0 spec for the `hr-capabilities-skills-framework` project. Your job is to find blockers, design flaws, scope creep, ambiguities, missing acceptance criteria, and gaps that would derail the build phase or produce an unfit-for-colleague deliverable.

**Read in order, then critique:**
1. `AGENTS.md` (workspace contract — review-protocol.md §3 output contract, §12 tier rules)
2. `docs/rubrics/review-protocol.md` (canonical mechanics)
3. `docs/rubrics/design-spec-adversarial.md` (your specific rubric)
4. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md` (brainstorm rationale; what was decided and why)
5. `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` (THE artifact)
6. `projects/hr-capabilities-skills-framework/state.md` + `state-issues.md` (project state)

**Do NOT review:**
- Source `.xlsx` files (gitignored, out-of-scope; treat schemas in §5 as the contract)
- `plan.md` (does not exist yet — this review is the gate before plan authoring)
- Any `scripts/`, `tests/`, `data/` paths (not yet implemented; spec describes the intent only)

---

## Required output format

Produce a single review document with this structure (per `docs/rubrics/review-protocol.md` §3):

```
# Codex spec adversarial review — hr-capabilities-skills-framework Phase 1.0
**Date:** YYYY-MM-DD
**Pass:** 1
**Verdict:** PASS | BLOCK
**Counts:** B<n> M<n> m<n>   (BLOCKER, MAJOR, MINOR)

## BLOCKERs
B1: <one-line summary>
- Where: spec.md §X.Y
- Why blocking: <reasoning>
- Suggested fix: <concrete>

## MAJORs
M1: ...

## MINORs
m1: ...

## NITs (optional, ungated)
n1: ...

## Notes
<any cross-cutting observations, scope concerns, or compliments>
```

Each finding must cite a specific section + line range in spec.md.

---

## Dimensions to scrutinize (non-exhaustive)

### Architecture (§4)
- Is the pipeline genuinely idempotent as claimed (§4.2)? Where could state diverge?
- Is the "CSV canonical, SQLite derived" split coherent? What happens if SQLite goes stale?
- Repo layout (§4.1): does anything belong elsewhere or is anything missing? Are gitignore boundaries clear?
- Is `propose_mappings.py` over-specified or under-specified for the agent loop it implies?

### Data schemas (§5)
- Are FK integrity constraints enforceable from CSV alone, or does the spec depend on SQLite?
- `mapping_id = <activity_id>__<skill_id>` — is this collision-resistant given activity-id formats like `7.1.1.1`? What if a skill_id contains `__`?
- Schema field `proposed_by` vs `reviewed_by` — does the workflow handle agent-then-human correctly? Edge case: agent re-proposes a previously-rejected mapping.
- `functions.yaml` (§5.4) — does the schema actually support the modularity claims of §8? What's missing for finance/IT extension?
- Acceptance criterion #3 (§11) requires `rationale` for Accepted/Rejected/NeedsReview but §5.3 says rationale is "optional for Proposed" — is this a usability footgun (agent proposes without rationale, human can't review without context)?

### Grading rubric (§6)
- Are the High/Med/Low examples sufficient to discriminate consistently across 98 activities × ~284 skills?
- Is "Centrality" (Core/Supporting) genuinely orthogonal to Relevance, or do they correlate so heavily one is redundant?
- Is the absence of Confidence as a dimension defensible, or will agent uncertainty leak in undetected?
- §6.4 "advisory not enforced" — is this the right call for a POC, or should `validate.py` block on zero-Accepted-Core activities?

### Output deliverable (§7)
- Tab structure: does the colleague get enough context from the Audit tab, or do rejected mappings need additional metadata?
- Column F handling — spec says "ignore pre-populated values" (§10 item 6) but Tab 1 description says "Column F populated with comma-separated Accepted skill names" — is there a collision risk if user has already populated it?

### Modularity hooks (§8)
- Do the hooks actually decouple HR-specific logic, or are there hidden HR-isms in scripts that would surface only when adding finance?
- Is the `--function` CLI arg a sufficient abstraction, or is per-function rubric override a YAGNI red flag?

### Testing strategy (§9)
- Is the test list sufficient to catch the failure modes implied by §10 (Excel auto-converts dotted IDs to floats; lockfile collisions; cost overruns)?
- The integration test for live LLM is "deferred to plan-phase" — should the spec commit to mock-vs-real now to bound build-phase scope?

### Acceptance criteria (§11)
- Are all 10 criteria objectively verifiable in CI? Which require human judgment?
- Criterion #5 ("reviewed with colleague at least once, feedback incorporated") — what counts as "incorporated"? Is this a soft acceptance?
- Is the count "exactly 284 rows / exactly 98 rows" robust if Lightcast/APQC ship a minor update?

### Scope discipline (§2 + §12)
- Anything in the spec that creeps beyond Phase 1.0 non-goals?
- Anything in non-goals that should actually be in 1.0 because deferring it makes 1.0 unfit?

### Open items (§10)
- Are these genuinely non-blocking for spec approval, or are any actually BLOCKERs masquerading as deferrals?

---

## Reviewer-side verification checklist (per `docs/rubrics/review-protocol.md` §11)

Before finalizing each finding, check:
- [ ] Cited section and line range exist in spec.md
- [ ] The "why blocking" reasoning is concrete (not stylistic preference)
- [ ] Suggested fix is actionable by the spec author (not "rewrite the section")
- [ ] BLOCKER vs MAJOR vs MINOR severity is calibrated per `review-protocol.md` §3 (BLOCKER = unfit for plan-phase; MAJOR = significant defect, should fix pre-plan; MINOR = improvement, defer-acceptable)

---

## Where to put your review output

Append your review **verbatim** under a new heading at the end of `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md`:

```
## REVIEW HISTORY — Codex spec adversarial 2026-MM-DD pass 1

<review body>
```

Per workspace policy (`docs/decisions/2026-04-15-codex-plugin-review-workflow.md`), plugin output is not durable until written into the active working file.

After writing, commit:
```
git add projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/intake-prompt.md
git commit -m "review(hr-capabilities-skills-framework): Codex spec adversarial pass 1 — <verdict>"
```

---

## Re-review trigger

If verdict = BLOCK, Claude Code addresses findings inline in spec.md, then re-invokes this prompt with `pass 2`. Repeat until PASS. Only then does Phase 1.0 advance to plan authoring (`superpowers:writing-plans`).

---

*Drafted by Claude Code, 2026-04-30. To be invoked after context clear by either continuing Claude Code session or by Codex directly.*
