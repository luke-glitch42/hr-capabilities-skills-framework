# HR Capabilities & Skills Framework — Phase 1.0 POC

Maps the 98 APQC PCF Level-4 activities under "Develop and Manage Human Capital" to Lightcast HR skills using a documented rubric and a hybrid agent-proposes / human-reviews workflow.

Spec: `phase-1.0-hr-mapping-poc/spec.md`. Plan: `phase-1.0-hr-mapping-poc/plan.md`.

## Source data

Two .xlsx files (gitignored — see `.gitignore`; obtained out-of-band):

- `Lightcast Skills Framework.xlsx` — place at this directory's root
- `APQC Process Classification Framework (PCF) - Cross-Industry - Excel Version 7.4_0.xlsx` — same

**Close Excel before running ingest.** Open files leave `~$<name>.xlsx` lockfiles which can cause openpyxl to fail with a confusing error.

## Pipeline

Run from the workspace root:

```bash
# 1. Ingest source xlsx → canonical CSVs (one-time per function)
python -m scripts.ingest_xlsx \
  --function hr \
  --lightcast "projects/hr-capabilities-skills-framework/Lightcast Skills Framework.xlsx" \
  --apqc      "projects/hr-capabilities-skills-framework/APQC Process Classification Framework (PCF) - Cross-Industry - Excel Version 7.4_0.xlsx" \
  --out-dir   projects/hr-capabilities-skills-framework/data

# 2. Agent-driven proposal pass (idempotent — only adds for uncovered activities)
#    fixture mode (default) reads canned responses; live mode calls Anthropic.
python -m scripts.propose_mappings \
  --function hr \
  --data-dir projects/hr-capabilities-skills-framework/data \
  --batch 10

# 3. (HUMAN REVIEW) Edit mapping_hr.csv directly:
#    - Promote rows: status Proposed → Accepted (or Rejected); fill rationale, reviewed_by, review_date.
#    - Commit edits.

# 4. Validate before export
python -m scripts.validate \
  --data-dir projects/hr-capabilities-skills-framework/data \
  --schema --rubric --strict-coverage

# 5. Export the colleague workbook
python -m scripts.export_xlsx \
  --data-dir projects/hr-capabilities-skills-framework/data \
  --out      projects/hr-capabilities-skills-framework/outputs/apqc_hr_with_mappings.xlsx

# 6. (Optional) Build the SQLite index for ad-hoc queries
python -m scripts.build_index \
  --data-dir projects/hr-capabilities-skills-framework/data \
  --db       projects/hr-capabilities-skills-framework/data/index.sqlite
```

(`cd projects/hr-capabilities-skills-framework && python -m scripts.<x>` also works if `scripts/` is treated as a package on `PYTHONPATH`.)

## LLM mode (M3 boundary)

`propose_mappings.py` reads the env var `HR_MAPPING_LLM_MODE`:

- `fixture` (default) — reads `HR_MAPPING_LLM_FIXTURE=<path/to/fixture.json>`. CI uses this.
- `live` — calls Anthropic API. Requires `ANTHROPIC_API_KEY`. Cost-sensitive: use `--batch 10` to sample quality before full runs.

## Strict coverage gate (M1)

- `validate.py --coverage` is advisory and exits 0 even if activities have 0 Accepted mappings.
- `validate.py --strict-coverage` exits 1 in the same situation; use it as a build gate.

## Colleague review (M4)

Before phase closeout, capture the colleague's review using `phase-1.0-hr-mapping-poc/colleague-review-template.md`:

- Item-level dispositions table is required.
- Save the filled instance as `phase-1.0-hr-mapping-poc/colleague-review-YYYY-MM-DD.md`.
- Reference it from `phase-1.0-hr-mapping-poc/readout.md` per the readout template.

## Adding a new function (extension seams)

The framework is config-driven for **declared seams** + minimal per-function code at **named seams**. The 1.0 promise is "documented extension seams", **not** "config-only extension".

### Config-driven (no code edits)

Add a stanza to `data/functions.yaml`:

```yaml
functions:
  finance:
    display_name: "Finance"
    lightcast_filter:
      column: categoryName
      value: "Finance"
    apqc_filter:
      tab: "..."
      level_value: 4
    mapping_csv: data/mapping_finance.csv
    rubric_path: data/rubric.md           # or data/rubric_finance.md if different
```

### Code seams (per-function edits expected)

The following named seams take per-function additions:

- `scripts/ingest_xlsx.py` — add a sibling `ingest_lightcast_<function>` and `ingest_apqc_<function>` if the source workbook column shapes differ. Wire into `main()` dispatch.
- `scripts/propose_mappings.py` — `_build_prompt` is rubric-anchored generic; if the new function needs a different prompt structure, override here.

Tests confirming the seams: `tests/test_functions_yaml_load.py`. Add per-function ingest tests as you add seams.

## Project layout

```
projects/hr-capabilities-skills-framework/
├── README.md          (this file)
├── data/              (canonical CSVs + functions.yaml + rubric.md)
├── scripts/           (5 CLI entry points + common.py)
├── tests/             (pytest)
├── outputs/           (gitignored — .xlsx exports)
└── phase-1.0-hr-mapping-poc/  (spec, plan, intake, readout, colleague-review records)
```
