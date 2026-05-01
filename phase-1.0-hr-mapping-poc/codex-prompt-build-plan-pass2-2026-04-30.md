You are performing a pass-2 delta review per rubric `build-plan-standard` for the claude-workspace repo at C:\Users\lukem\Desktop\claude-workspace.

**Project slug:** hr-capabilities-skills-framework
**Phase:** 1.0 — hr-mapping-poc
**Tier:** Standard (per `phase-1.0-hr-mapping-poc/intake-prompt.md` `**Tier:**` frontmatter)
**Gate:** `design → build` (review subject = `plan.md`; spec already passed dual-spec-gate pass-2 PASS at `daea687`)
**Scope:** delta only (M1 + M2 + M3 closure verification; pass-1 m1 was non-blocking, no action expected)
**Mode:** standard
**Reviewer identity:** Codex
**Lead:** Claude Code
**Pass-1 review record:** appended at `plan.md` bottom under heading `# 2026-04-30 — Codex Review [standard] [full] [rubric: build-plan-standard]` — verdict was `block` with M1+M2+M3 + non-blocking m1.
**Pass-1 commit:** `57552ad` (plan committed) → pass-1 review BLOCK appended to `plan.md`
**Amendment commit:** `4fb6fcf` (this is the artifact you are reviewing — `git diff 57552ad 4fb6fcf -- projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` shows the amendments)

## Critical scoping discipline (per review-protocol.md §12)

**Delta scope only.** Do NOT re-review pass-1 areas already cleared (Strengths block from pass-1, the Plan-phase-inputs disposition table, Tasks 1-17 except where M1/M2/M3 amendments touched them, the m1 non-blocking template-fill items). Do NOT introduce net-new findings unrelated to M1/M2/M3 unless they are load-bearing BLOCKERs (e.g., the amendment broke an existing PASS area). Standard tier = single review at this gate; pass-2 delta closes the gate or returns BLOCK on residual issues.

Findings categorized BLOCKER / MAJOR / minor; gate decision is `pass | block`. Block on any unaddressed BLOCKER or MAJOR.

## Files to read

Primary subject:
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` (post-amendment state at `4fb6fcf`)

Pass-1 record (cited, not re-reviewed):
- The pass-1 review block at the bottom of `plan.md` — read M1/M2/M3 statements + suggested resolutions to verify each amendment closes the finding as proposed.

Diff artifact (suggested — confirms surface area):
- Run: `git diff 57552ad 4fb6fcf -- projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md`
- This shows ONLY the amendment surface area; use it to bound delta-scope reading.

Supporting context (cross-checks; not subjects):
- `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` (frozen at `daea687`)
- `AGENTS.md:174` (single-scope commit rule the M1 preflight enforces)
- `.githooks/pre-commit:36-55` (scope-group definitions; verify M2 BUNDLE_OK declarations name correct scopes)
- `docs/rubrics/build-closeout-standard.md` (verify Task 18 cites the correct rubric file by name)
- `docs/rubrics/review-protocol.md` §3 (output contract), §12 (Standard tier closeout = dual review — verify Task 18 acknowledges this)
- `docs/project-lifecycle.md` (verify Task 18 Step 5 lifecycle transition is correctly described)

## Delta-review checklist

For each pass-1 finding, verify the amendment closes it as the suggested resolution proposed. CLOSE / OPEN-WITH-RESIDUAL / NEW-FINDING-INTRODUCED.

### M1 — Commit preflight before every commit point

**Pass-1 ask:** add a reusable commit preflight (full `git status` read + unrelated-staged unstage + explicit per-file staging) before every commit point.

**Verify:**
1. A "Commit Preflight Protocol" section exists in `plan.md` (currently lines 85+) with the 6-step preflight (`git status` full / read every row / `git restore --staged` for unrelated / explicit-path stage / `git status --short` confirm / commit).
2. The protocol declares itself as the **implicit Step 0** for every "Commit" step in the plan (universal applicability — sufficient to satisfy Codex pass-1 "before every commit point" without per-task duplication).
3. The protocol explicitly references the BUNDLE_OK=1 carve-out for cross-scope state/index milestone commits, naming the scope groups (`project:hr-capabilities-skills-framework` + `projects-root` for `projects/INDEX.md`) per `.githooks/pre-commit:36-55`.
4. The HALT-on-failure clause is present (if preflight fails — e.g., unrelated staged content found — executor must surface to user before proceeding).

**Pass criterion:** all four → CLOSE. If the protocol exists but does NOT declare universal applicability (i.e., it is a free-floating doc that no commit step references implicitly or explicitly), flag as residual MAJOR.

### M2 — Post-build transitions (state milestones + readout authoring + closeout review dispatch)

**Pass-1 ask:** state/index milestone updates after Task 1 (`build-scaffolded`), Task 15 (`build-smoke-passing`), Task 17 (`build-complete`); readout-authoring step that fills `readout.md` from the template; closeout-review dispatch using `build-closeout-standard` (NOT `closeout-review-standard`) via stdin pattern.

**Verify:**
1. **Task 1 milestone:** new step at end of Task 1 (currently Step 9, line ~330) updates state.md (`## Last updated`, `## Active task` with sub-state `build-scaffolded`) + INDEX.md (HR row Last-touched cell), and commits with `BUNDLE_OK=1` justified.
2. **Task 15 milestone:** new step at end of Task 15 (currently Step 5, line ~2688) updates state.md (`## Active task` with sub-state `build-smoke-passing`) + INDEX.md, and commits with `BUNDLE_OK=1` justified.
3. **Task 17 readout authoring:** Task 17 Step 3 explicitly creates `readout.md` by copying `readout-template.md` (created in Task 14) and filling each required section: Mappings produced / Coverage report / Colleague Review (M4 evidence requirement) / Modularity hooks / Open items. The readout is named as the **closeout-gate review subject** (cross-references `docs/rubrics/build-closeout-standard.md`).
4. **Task 17 commit:** Step 6 stages readout.md + state.md + INDEX.md with `BUNDLE_OK=1` justified.
5. **Task 18 closeout-review dispatch:** new task with: (a) prompt authoring step citing rubric **`build-closeout-standard`** (not `closeout-review-standard`) by exact filename match to `docs/rubrics/build-closeout-standard.md`; (b) stdin dispatch via `cat <prompt>.md | codex exec --full-auto -` per memory `feedback_codex_stdin_blocker.md`; (c) findings-handling loop (adopt/reject/defer; pass-2 delta if BLOCK); (d) commit step for review record (single-scope HR, no BUNDLE_OK); (e) lifecycle transition step `build → closeout` with state.md + INDEX.md update + BUNDLE_OK=1 commit. Verify Task 18 acknowledges Standard-tier closeout = **dual review** per `review-protocol.md` §12 (i.e., the pass-1 step is documented as the first of a potential dual review, not assumed to be the only review).

**Pass criterion:** all five → CLOSE. Residual gaps (e.g., wrong rubric name; missing dual-review acknowledgment; missing lifecycle transition; missing readout-template field) → MAJOR.

### M3 — Strict-coverage failure to stderr + capsys.err assertion

**Pass-1 ask:** `validate.py` strict-coverage failure to `sys.stderr`; test asserts on `capsys.err` for both the marker (`STRICT-COVERAGE: FAIL`) and at least one uncovered activity_id.

**Verify:**
1. Task 8 implementation block (line ~1638-1660) imports `sys` (or notes `import sys` is added if missing).
2. The `print(...)` for the strict-coverage failure uses `file=sys.stderr` AND the failure message itself names the uncovered activities (e.g., includes `", ".join(rep["activities_with_zero_accepted"])` or equivalent — the message is self-contained on stderr, not requiring readers to also parse stdout).
3. `test_strict_coverage_exits_1_on_uncovered_activity` accepts a `capsys` fixture and asserts BOTH `"STRICT-COVERAGE: FAIL" in captured.err` AND a specific uncovered activity_id (e.g., `"7.1.1.1"`) appears in `captured.err`.
4. `test_coverage_alone_exits_0_on_uncovered_activity` is amended (or new) to assert that advisory-only (`--coverage` without `--strict-coverage`) does **NOT** emit the strict-coverage failure line on stderr (negative assertion ensures stream separation is enforced both ways).

**Pass criterion:** all four → CLOSE. Residual issues (failure message is not self-contained on stderr; tests don't include the negative-stderr assertion) → MAJOR.

### m1 — non-blocking (no action expected)

Pass-1 classified the template fill-ins (`<git sha>`, `<count>`, etc.) as acceptable operator-fill markers, not executable placeholders. Verify no NEW executable placeholders were introduced by the amendments (i.e., the new commit-preflight section, the state-milestone steps, Task 18, and the Task 8 amendments do NOT introduce `<bash-executable placeholder>` tokens inside runnable command blocks). If they do → BLOCKER.

## Reviewer-side verification (per review-protocol.md §11)

For any finding, cite file:line evidence. Do not rely on plan's self-claim — read the cited files directly. Required pre-application checks (1–6):

1. Heading format compliance (the heading you append must match §3 exactly).
2. Subject-rubric fit (`build-plan-standard` is appropriate for the plan.md at `design → build` gate).
3. Subject-components completeness (plan.md is the only primary subject; spec.md cited as approved dependency).
4. Content-class clearance (`internal`).
5. Auxiliary-checklist disclosure (`none`).
6. Suspension-pattern N/A.

## Required output

Append your pass-2 delta review to the bottom of `plan.md` under this exact heading per protocol §3:

```
# 2026-04-30 — Codex Review [standard] [delta] [rubric: build-plan-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md]: hr-capabilities-skills-framework
```

Required body fields per §3 output contract:
- `**Subject components:**` — plan.md only (delta scope).
- `**Content-class clearance:**` — `internal`.
- `**Auxiliary checklist:**` — `none`.
- `**Pass:**` `2` (delta).
- `**Pass-1 reference:**` — cite the pass-1 review block heading + verdict.

Body structure:
1. **Decision:** `pass` or `block`.
2. **Closure summary table:** rows for M1, M2, M3, m1 with columns `Status` (CLOSED / OPEN-RESIDUAL) and `Evidence (file:line)`.
3. **Findings (if block):** numbered. New findings introduced by amendments use a fresh series (e.g., M4, M5...) — but reserve those numbers ONLY if the amendment created a new defect.
4. **Strengths (if any):** brief.
5. **Overall assessment:** 2-3 sentences.
6. **Sentinel (last line, exactly):** `decision=pass,` or `decision=block,`

If pass-1 findings are all CLOSED with no new defects introduced, return `pass` and the sentinel `decision=pass,`.
