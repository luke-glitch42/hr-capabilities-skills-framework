# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-05-02 — Claude Code (Phase 1.0 closeout; build-closeout-standard PASS pass-3; lifecycle advanced to closeout)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md` — closeout evidence; all 3 standard-tier review gates PASS. Plan at `phase-1.0-hr-mapping-poc/plan.md`; spec at `phase-1.0-hr-mapping-poc/spec.md`.

## Active task

Phase 1.0 **closeout** — lifecycle state `closeout`. All 18 plan tasks complete. Build-closeout-standard review PASS (pass-3, `8f9a192`). T0 pipeline still requires user action (ANTHROPIC_API_KEY).

## T0 deliverable status

T0: `outputs/apqc_hr_with_mappings.xlsx` — **IN PROGRESS (user action required)**
- Real data CSVs committed (284 skills, 98 activities) at `b175506`
- `mapping_hr.csv`: headers-only; pending live-mode LLM propose run
- Blocker: `ANTHROPIC_API_KEY` not in env; user must set it and run:
  1. `HR_MAPPING_LLM_MODE=live python -m scripts.propose_mappings --function hr --data-dir projects/hr-capabilities-skills-framework/data --batch 10` (sample first)
  2. Full run (omit `--batch`)
  3. Human review of `mapping_hr.csv` — promote Proposed→Accepted/Rejected; fill rationale/reviewed_by/review_date
  4. `python -m scripts.validate --data-dir projects/hr-capabilities-skills-framework/data --schema --rubric --strict-coverage`
  5. `python -m scripts.export_xlsx --function hr --data-dir projects/hr-capabilities-skills-framework/data --output projects/hr-capabilities-skills-framework/outputs/apqc_hr_with_mappings.xlsx`
- Hard deadline: colleague meeting **2026-05-05**

## Next 3 concrete actions

1. **User runs T0 pipeline** (see above) — produces `outputs/apqc_hr_with_mappings.xlsx`
2. **Colleague session (2026-05-05)** — walk through xlsx with colleague; fill `colleague-review-template.md`; incorporate feedback; re-export xlsx; update readout.md §Colleague Review
3. **Advance to archived** — once colleague review is complete and readout is updated, advance lifecycle to `archived` and move project to `projects/archive/`

## Blockers / risks

- **T0 production blocked:** `ANTHROPIC_API_KEY` not set; user must run propose step
- **Colleague session deadline:** 2026-05-05; xlsx must exist before then
- **Stray file:** `hr-skills-framework_prompt-working file.md` — classified `deferred` in readout Open items; will be handled at parallel-session closeout

## Last commit

`8f9a192` — review(hr-capabilities-skills-framework): commit pass-2 closeout artifacts; document M3 sandbox constraint

Prior relevant commits:
- `b9893d4` — amendments M1/M2/M3 to readout; pass-1 artifacts committed
- `df4f1ae` — Task 17 build-complete milestone; readout + state authored
- `b175506` — fix(hr-ingest): normalize real APQC column names; commit real-data CSVs (E1)

## Role assignment

- Lead: Claude Code (plan authoring + build execution Tasks 1-18)
- Reviewer: Codex (build-closeout-standard PASS pass-3 at `8f9a192`)
