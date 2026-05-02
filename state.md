# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-05-02 — Claude Code (Phase 1.0 build-complete; readout authored; closeout review pending)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` — 18-task TDD plan; Tasks 1-17 complete. Errata E1 at bottom. Spec at `phase-1.0-hr-mapping-poc/spec.md` APPROVED. Readout at `phase-1.0-hr-mapping-poc/readout.md`.

## Active task

Phase 1.0 build complete; sub-state `build-complete`; next: Task 18 closeout review dispatch (Codex `build-closeout-standard` pass-1)

## T0 deliverable status

T0: `outputs/apqc_hr_with_mappings.xlsx` — **IN PROGRESS**
- Real data CSVs committed (284 skills, 98 activities) at `b175506`
- mapping_hr.csv: headers-only; pending live-mode LLM propose run
- Blocker: `ANTHROPIC_API_KEY` not in env; user must set it and run `HR_MAPPING_LLM_MODE=live python -m scripts.propose_mappings --function hr --data-dir projects/hr-capabilities-skills-framework/data --batch 10` then review mapping_hr.csv
- Hard deadline: colleague meeting 2026-05-05

## Next 3 concrete actions

1. **User runs T0 pipeline:** Set `ANTHROPIC_API_KEY`, run `HR_MAPPING_LLM_MODE=live python -m scripts.propose_mappings --function hr --data-dir projects/hr-capabilities-skills-framework/data --batch 10` (sample 10 first), review quality, then full run; edit mapping_hr.csv to promote Proposed→Accepted; run `validate --schema --rubric --strict-coverage`; run `export_xlsx` → xlsx
2. **Task 18:** dispatch `build-closeout-standard` pass-1 via Codex stdin pattern; subject = `readout.md`
3. **Colleague session (2026-05-05):** walk through xlsx; fill colleague-review template; re-export

## Blockers / risks

- **T0 production blocked:** `ANTHROPIC_API_KEY` not in Claude Code env; user must run propose_mappings step manually or in a shell with API key set
- **Colleague session deadline:** 2026-05-05; T0 xlsx must exist before then
- **Parallel-session staging contamination:** mitigated by Commit Preflight Protocol + `.githooks/pre-commit`

## Last commit

`7d61230` — chore(hr-mapping): seed empty mapping_hr.csv (headers only; pending live-mode LLM run)

Prior relevant commits:
- `b175506` — fix(hr-ingest): normalize real APQC column names; commit real-data CSVs (E1)
- `77f7ed8` — docs(hr-mapping): finalize README — pipeline, LLM modes, extension-seam contract
- `2f6fb51` — test(hr-mapping): Task 15 E2E pipeline smoke (build-smoke-passing)

## Role assignment

- Lead: Claude Code (plan authoring + build execution Tasks 1-17)
- Reviewer: Codex (build-plan pass-1 BLOCK + pass-2 PASS; closeout review pending Task 18)
