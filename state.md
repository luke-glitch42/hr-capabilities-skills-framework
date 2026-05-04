# current-state — hr-capabilities-skills-framework

> Replaceable snapshot for this project only. Overwrite completely at each handoff or session end.
> Not an append-only log. Incoming agent reads: AGENTS.md → projects/INDEX.md → this file → git log --oneline -5

---

## Last updated

2026-05-04 — Claude Code (closeout artifacts committed; readout updated; team takeaways written; awaiting colleague review 2026-05-05; GitHub decoupling in progress)

## Working file

`projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md` — closeout evidence; all 3 standard-tier review gates PASS. Plan at `phase-1.0-hr-mapping-poc/plan.md`; spec at `phase-1.0-hr-mapping-poc/spec.md`.

## Active task

Phase 1.0 **closeout** — lifecycle state `closeout`. All 18 plan tasks complete. Build-closeout-standard review PASS (pass-3, `8f9a192`). T0 xlsx produced. Readout updated to reflect in-session generation. Team takeaways written (`VAULT/raw/internal/team-takeaways/2026-05-04-hr-mapping-poc-closeout.md`). **Awaiting colleague review and GitHub decoupling.**

## T0 deliverable status

T0: `outputs/apqc_hr_with_mappings.xlsx` — **IN PROGRESS (human review pending)**
- `mapping_hr.csv`: 490 Proposed rows covering 98/98 APQC HCM activities (5 skills each); proposed_by `agent:claude-sonnet-4-6` on 2026-05-03
- Schema: PASS. Rubric: PASS. Strict-coverage: FAIL (expected — all rows Proposed; requires human Accepted promotion)
- `outputs/apqc_hr_with_mappings.xlsx` — 19.5KB; 5 individual `Lightcast Skill 1–5` columns; HCM tab: 99 rows; Audit tab: 491 rows
- Export command: `python -m scripts.export_xlsx --function hr --data-dir data --out outputs/apqc_hr_with_mappings.xlsx --include-proposed`
- **Next user action:** Open xlsx with colleague on 2026-05-05; promote Proposed→Accepted/Rejected; fill reviewed_by/review_date
- After human review: re-run `python -m scripts.validate --data-dir data --schema --rubric --strict-coverage` then re-export xlsx (omit `--include-proposed` for final deliverable)

## Next 3 concrete actions

1. **Colleague session (2026-05-05)** — walk through xlsx; promote rows to Accepted/Rejected; fill `colleague-review-template.md`; re-export xlsx; update readout.md §Colleague Review
2. **GitHub decoupling** — create separate public GitHub repo for this project so colleague can access files; see guidance in session transcript or ask Claude Code to walk through `gh repo create` steps
3. **Advance to archived** — once colleague review complete and readout updated, advance lifecycle to `archived` and move project to `projects/archive/`

## Blockers / risks

- **Colleague session deadline:** 2026-05-05; xlsx exists and is ready
- **Strict-coverage gate:** will pass once human reviewer promotes ≥1 row per activity to Accepted
- **GitHub decoupling:** colleague needs public access to project files without exposing full claude-workspace repo; approach TBD (new standalone repo recommended)
- **Stray file:** `hr-skills-framework_prompt-working file.md` — classified `deferred` in readout Open items; will be handled at parallel-session closeout

## Last commit

`f5ff018` — feat(hr-capabilities-skills-framework): split LightCast skill(s) into 5 individual columns in xlsx

Prior relevant commits:
- `e694fcd` — fix(hr-capabilities-skills-framework): add --include-proposed flag to export_xlsx
- `2007748` — feat(hr-capabilities-skills-framework): generate 490 Proposed mappings; export xlsx T0 deliverable
- `8f9a192` — review(hr-capabilities-skills-framework): commit pass-2 closeout artifacts; document M3 sandbox constraint

## Role assignment

- Lead: Claude Code (plan authoring + build execution Tasks 1-18 + T0 in-session generation)
- Reviewer: Codex (build-closeout-standard PASS pass-3 at `8f9a192`)
