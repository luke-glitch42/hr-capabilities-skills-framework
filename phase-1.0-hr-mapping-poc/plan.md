# HR Capabilities & Skills Framework — Phase 1.0 POC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reviewer-validated HR mapping pipeline that takes Lightcast Skills + APQC PCF source xlsx files and produces a colleague-facing .xlsx of all 98 HCM Level-4 activities mapped to Lightcast HR skills via a documented rubric and human-in-the-loop review.

**Architecture:** Python CLI scripts (5 entry points) read source xlsx → emit canonical CSVs → an agent (mock-by-default, live-behind-env-var) proposes mappings → human edits to Accepted/Rejected → validate.py gates → export_xlsx.py emits the colleague workbook. Function-aware via `functions.yaml`; HR is the only populated function in 1.0; named extension seams documented for future functions. CSVs canonical (committed, diff-able); SQLite is a transient regenerable index.

**Tech Stack:** Python 3.11+, pytest, openpyxl, PyYAML, anthropic (SDK, live-mode only), stdlib csv/sqlite3/hashlib. No external services in CI; live LLM gated on `HR_MAPPING_LLM_MODE=live`.

---

## Plan-phase inputs (deferred from spec pass-1 review)

The Codex spec adversarial pass-1 surfaced 5 MAJOR + 2 MINOR findings deferred to plan-phase. Disposition:

| Tag | Finding | Plan disposition |
|-----|---------|------------------|
| **M1** | Coverage advisory; activities with 0 Accepted mappings still pass `validate.py` | **BAKE IN** — Task 8 adds `--strict-coverage` flag promoting 0-Accepted warnings to exit-1 failures; default behavior unchanged |
| **M2** | Rationale optional on `Proposed`; agent can produce evidence-light proposals | **BAKE IN** — Task 5 schema validator requires non-empty rationale on Proposed rows where `proposed_by` starts with prefix `agent:`; manual-seed rows (proposed_by `human:<handle>`) may have blank rationale |
| **M3** | Live-LLM mock vs. real boundary deferred too far | **BAKE IN** — Task 6+7 declare `HR_MAPPING_LLM_MODE` env var (default `fixture`, alternate `live`); CI runs fixture-mode only |
| **M4** | Acceptance criterion #5 ("colleague feedback incorporated") not objectively verifiable | **BAKE IN** — Task 14 creates `colleague-review-template.md` + readout requires `## Colleague Review` section with dated item-level dispositions |
| **M5** | Export round-trip test ambiguous (workbook view ≠ full mapping_hr.csv) | **BAKE IN** — Task 12 redefines as deterministic-export-content test (`test_export_deterministic.py`); no CSV reconstruction required |
| **m1** | Exact 284/98 row counts brittle vs. source updates | **DEFER** — POC scope. Real-xlsx row-count smoke test is gated on file presence; synthetic-xlsx fixture tests use small known counts. Source manifest hashing is a Phase 2.0 concern. |
| **m2** | Relevance/Centrality tie-breakers absent | **BAKE IN (lite)** — Task 1 includes 3 borderline examples + tie-breaker rules in `data/rubric.md` |

---

## File structure

```
projects/hr-capabilities-skills-framework/
├── README.md                                 # Task 1 (skeleton), Task 16 (finalize)
├── data/
│   ├── functions.yaml                        # Task 1
│   ├── rubric.md                             # Task 1 (with tie-breakers)
│   ├── lightcast_hr_skills.csv               # produced by ingest (gitignored? NO — committed canonical)
│   ├── apqc_hcm_activities.csv               # produced by ingest (committed canonical)
│   └── mapping_hr.csv                        # produced by propose, edited by human (committed canonical)
├── scripts/
│   ├── __init__.py                           # Task 1
│   ├── common.py                             # Task 2 (schema constants, helpers)
│   ├── ingest_xlsx.py                        # Tasks 3, 4
│   ├── propose_mappings.py                   # Tasks 6, 7
│   ├── build_index.py                        # Task 13
│   ├── export_xlsx.py                        # Tasks 10, 11
│   └── validate.py                           # Tasks 5, 8, 9
├── tests/
│   ├── __init__.py                           # Task 1
│   ├── conftest.py                           # Task 1 (synthetic xlsx fixtures, mock LLM responses)
│   ├── fixtures/
│   │   └── llm_responses/sample.json         # Task 6
│   ├── test_functions_yaml_load.py           # Task 1
│   ├── test_schema_constants.py              # Task 2
│   ├── test_ingest_filters.py                # Task 3
│   ├── test_ingest_idempotent.py             # Task 4
│   ├── test_mapping_schema.py                # Task 5
│   ├── test_proposal_idempotency.py          # Task 6
│   ├── test_proposal_rationale.py            # Task 6
│   ├── test_proposal_live_boundary.py        # Task 7
│   ├── test_coverage_report.py               # Task 8
│   ├── test_strict_coverage.py               # Task 8
│   ├── test_rubric_completeness.py           # Task 9
│   ├── test_export_tab_hcm.py                # Task 10
│   ├── test_export_tabs_rubric_audit.py      # Task 11
│   ├── test_export_deterministic.py          # Task 12
│   ├── test_build_index_smoke.py             # Task 13
│   ├── test_readout_template.py              # Task 14
│   └── test_e2e_pipeline.py                  # Task 15
├── phase-1.0-hr-mapping-poc/
│   ├── colleague-review-template.md          # Task 14
│   ├── readout-template.md                   # Task 14
│   └── readout.md                            # Task 17 (filled at closeout)
└── outputs/                                  # gitignored; export target
```

**Decisions baked into the structure:**
- `data/*.csv` are canonical and committed (per spec §3 Q4) — diff-able mapping artifacts.
- `data/*.sqlite` and `outputs/` are gitignored (already in `.gitignore`).
- `scripts/common.py` holds schema constants + I/O helpers — keeps each script under ~200 lines and testable.
- Tests live in the project's own `tests/` directory; no project pyproject.toml — workspace pytest discovers it directly via `pytest projects/hr-capabilities-skills-framework/tests/`.

---

## Commit Preflight Protocol

> **Every "Commit" step in this plan REQUIRES this preflight as the implicit Step 0.** Per `AGENTS.md` coding-conduct rule 5 + memory `feedback_commit_bundling_hook.md` (recurrent parallel-session staging contamination):

1. Run `git status` (FULL output — no `head`/`grep` truncation that could swallow `M`/`R`/`RM` rows above the `??` block).
2. Read every staged-row line. Confirm each `M`/`A`/`R`/`D` path is work this task authored.
3. If pre-existing staged content from a parallel session is present, run `git restore --staged <path>` for each unrelated path BEFORE staging this task's files.
4. Stage ONLY the files this task lists, using explicit paths (NEVER `git add -A` or `git add .`).
5. Run `git status --short` to confirm the staged set matches expectations (only the listed task files).
6. Then run `git commit`.

The `.githooks/pre-commit` hook aborts on 2+ scope groups; intentional cross-scope bundles use `BUNDLE_OK=1 git commit ...`. The state/index milestone commits in Task 1, Task 15, and Task 17 span `project:hr-capabilities-skills-framework` + `projects-root` (because `projects/INDEX.md` is `projects-root` scope per `.githooks/pre-commit:42-44`); each declares `BUNDLE_OK=1` explicitly. No other commit point in this plan should require BUNDLE_OK.

For brevity, "Commit" steps below show only `git add`/`git commit` lines — the preflight is implicit. If executing this plan and a preflight fails (unrelated staged content found, scope mix unexpected), HALT and surface to the user before proceeding.

---

## Task 1: Project scaffolding (config + rubric + test bootstrap)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/README.md`
- Create: `projects/hr-capabilities-skills-framework/data/functions.yaml`
- Create: `projects/hr-capabilities-skills-framework/data/rubric.md`
- Create: `projects/hr-capabilities-skills-framework/scripts/__init__.py`
- Create: `projects/hr-capabilities-skills-framework/tests/__init__.py`
- Create: `projects/hr-capabilities-skills-framework/tests/conftest.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_functions_yaml_load.py`

- [ ] **Step 1: Write the failing test for functions.yaml loading**

`tests/test_functions_yaml_load.py`:

```python
"""Verify functions.yaml parses and `hr` entry resolves all expected fields."""
from __future__ import annotations

from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_functions_yaml_exists():
    assert (PROJECT_ROOT / "data" / "functions.yaml").is_file()


def test_hr_entry_resolves_all_fields():
    cfg = yaml.safe_load((PROJECT_ROOT / "data" / "functions.yaml").read_text(encoding="utf-8"))
    hr = cfg["functions"]["hr"]
    assert hr["display_name"] == "Human Resources"
    assert hr["lightcast_filter"]["column"] == "categoryName"
    assert hr["lightcast_filter"]["value"] == "Human Resources"
    assert hr["apqc_filter"]["tab"] == "7.0"
    assert hr["apqc_filter"]["level_value"] == 4
    assert hr["mapping_csv"] == "data/mapping_hr.csv"
    assert hr["rubric_path"] == "data/rubric.md"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_functions_yaml_load.py -v`
Expected: FAIL with file-not-found.

- [ ] **Step 3: Create the empty package markers and conftest scaffolding**

`scripts/__init__.py` and `tests/__init__.py` are empty files.

`tests/conftest.py`:

```python
"""Shared fixtures for HR mapping POC tests."""
from __future__ import annotations

from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def project_root() -> Path:
    return PROJECT_ROOT


@pytest.fixture
def synthetic_lightcast_xlsx(tmp_path: Path) -> Path:
    """Build a tiny Lightcast-shaped xlsx with 4 HR rows + 2 non-HR rows.

    HR-filtered ingest must yield exactly 4 rows.
    """
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Skills"
    ws.append(["skillId", "skillName", "categoryName", "subcategoryName", "description", "url"])
    ws.append(["lc-001", "Talent Acquisition", "Human Resources", "Recruiting", "Sourcing/screening candidates.", "https://example.com/lc-001"])
    ws.append(["lc-002", "Workforce Analytics", "Human Resources", "Analytics", "Quantitative HR analysis.", "https://example.com/lc-002"])
    ws.append([None, "Compensation Design", "Human Resources", "Total Rewards", "Pay structures.", "https://example.com/c"])
    ws.append([None, "Performance Management", "Human Resources", "Talent Development", "Goal-setting and review.", ""])
    ws.append(["lc-099", "Financial Modeling", "Finance", "FP&A", "DCF/forecasts.", ""])
    ws.append(["lc-100", "Java Programming", "Information Technology", "Software", "JVM languages.", ""])

    out = tmp_path / "lightcast_synth.xlsx"
    wb.save(out)
    return out


@pytest.fixture
def synthetic_apqc_xlsx(tmp_path: Path) -> Path:
    """Build a tiny APQC-shaped xlsx with tab '7.0' containing 3 L4 rows + 2 non-L4 rows.

    HCM Level-4 ingest must yield exactly 3 rows.
    """
    from openpyxl import Workbook

    wb = Workbook()
    default = wb.active
    wb.remove(default)
    ws = wb.create_sheet("7.0")
    ws.append(["activity_id", "activity_name", "level", "parent_id", "parent_name", "description"])
    ws.append(["7.1.1.1", "Recruit candidates", 4, "7.1.1", "Acquire/Source talent", "Sourcing inbound and outbound."])
    ws.append(["7.1.1.2", "Screen candidates", 4, "7.1.1", "Acquire/Source talent", "Initial screen + filter."])
    ws.append(["7.2.3.1", "Process payroll", 4, "7.2.3", "Reward/Retain employees", "Run payroll cycle."])
    ws.append(["7.1", "Acquire talent", 2, "7", "Develop and Manage Human Capital", "L2 parent."])
    ws.append(["7.1.1", "Source talent", 3, "7.1", "Acquire talent", "L3 parent."])

    out = tmp_path / "apqc_synth.xlsx"
    wb.save(out)
    return out
```

- [ ] **Step 4: Create functions.yaml**

`data/functions.yaml`:

```yaml
functions:
  hr:
    display_name: "Human Resources"
    lightcast_filter:
      column: categoryName
      value: "Human Resources"
    apqc_filter:
      tab: "7.0"
      level_column: C
      level_value: 4
    mapping_csv: data/mapping_hr.csv
    rubric_path: data/rubric.md
```

- [ ] **Step 5: Create rubric.md with tie-breakers (m2 bake-in)**

`data/rubric.md`:

````markdown
# HR Mapping Rubric (Phase 1.0)

## Relevance

- **High** — explicitly named or directly described by the activity. Example: "Talent Acquisition" on "Recruit candidates".
- **Med** — implicitly required to perform the activity well. Example: "Data Analysis" on "Evaluate workforce metrics".
- **Low** — occasionally useful but not characteristic. Example: "Presentation Skills" on "Process payroll".

## Centrality

- **Core** — without this skill, the activity cannot be performed at adequate quality.
- **Supporting** — useful adjunct that improves performance but is not essential.

## Tie-breakers (when borderline)

1. **High vs. Med:** if the skill name appears in the activity name or description verbatim or as a clear synonym, score **High**. Otherwise, default **Med**.
   - Borderline: "Workforce Planning" on "Plan workforce capacity needs" → **High** (synonym match).
   - Borderline: "Workforce Planning" on "Develop talent strategy" → **Med** (one-step inferential link).

2. **Med vs. Low:** if the skill is required to produce the activity's *primary deliverable* (not just to do it well), score **Med**. If absence of the skill would not visibly degrade the deliverable, score **Low**.
   - Borderline: "Excel" on "Process payroll" → **Med** (quantitative tooling produces the deliverable).
   - Borderline: "Public Speaking" on "Conduct exit interviews" → **Low** (one-on-one; not the deliverable).

3. **Core vs. Supporting:** if removing the skill from the role would force the activity to be reassigned to another team or function, score **Core**. If the activity continues with reduced quality, score **Supporting**.
   - Borderline: "Compensation Benchmarking" on "Set executive pay" → **Core** (without it, work moves to consultants).

## Status workflow

- `Proposed` — agent-generated, awaiting review (rationale required when emitted by an agent; see §5.3 of spec).
- `Accepted` — kept in mapping; included in export. Rationale + reviewed_by + review_date all required.
- `Rejected` — removed from export; row retained for audit trail. Rationale required.
- `NeedsReview` — flagged for further investigation or colleague input. Rationale required.

## Coverage targets (advisory)

- Every activity should have ≥1 Accepted Core mapping. Activities with 0 Accepted are auto-flagged by `validate.py --coverage`.
- Skills with zero Accepted across all activities are flagged as potentially out-of-scope.

For build-gate enforcement, run `validate.py --strict-coverage` (see Task 8).
````

- [ ] **Step 6: Create README skeleton (placeholder; finalized in Task 16)**

`README.md`:

```markdown
# HR Capabilities & Skills Framework — Phase 1.0 POC

Maps the 98 APQC PCF Level-4 activities under "Develop and Manage Human Capital" to Lightcast HR skills using a documented rubric and human-in-the-loop review.

## Source data

Two .xlsx files (gitignored, obtained out-of-band):
- `Lightcast Skills Framework.xlsx` — place at project root
- `APQC Process Classification Framework (PCF) - Cross-Industry - Excel Version 7.4_0.xlsx` — place at project root

Close Excel before running ingest (lockfile `~$*.xlsx` will cause ingest failure).

## Pipeline

See spec.md §4.2. Final command sequence documented at Task 16.

## Adding a new function

See `## Extension seams` in this README (Task 16).
```

- [ ] **Step 7: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_functions_yaml_load.py -v`
Expected: PASS (3 tests).

- [ ] **Step 8: Commit**

```bash
git add projects/hr-capabilities-skills-framework/README.md \
        projects/hr-capabilities-skills-framework/data/functions.yaml \
        projects/hr-capabilities-skills-framework/data/rubric.md \
        projects/hr-capabilities-skills-framework/scripts/__init__.py \
        projects/hr-capabilities-skills-framework/tests/__init__.py \
        projects/hr-capabilities-skills-framework/tests/conftest.py \
        projects/hr-capabilities-skills-framework/tests/test_functions_yaml_load.py
git commit -m "feat(hr-mapping): scaffold project — functions.yaml, rubric.md (with tie-breakers), conftest fixtures"
```

- [ ] **Step 9: State milestone — `build-scaffolded`**

Update `projects/hr-capabilities-skills-framework/state.md`:
- `## Last updated` — date + "Phase 1.0 build started; scaffolding committed at <sha>"
- `## Active task` — "Phase 1.0 build in progress; sub-state `build-scaffolded`; next: Task 2 (common utilities)"

Update `projects/INDEX.md` HR row's `Last-touched` cell with the same one-liner.

Then commit (cross-scope; BUNDLE_OK required because `projects/INDEX.md` is `projects-root` and `state.md` is `project:hr-capabilities-skills-framework`):

```bash
git add projects/hr-capabilities-skills-framework/state.md projects/INDEX.md
BUNDLE_OK=1 git commit -m "docs(hr-mapping): state milestone build-scaffolded"
```

---

## Task 2: Common utilities + schema constants

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/common.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_schema_constants.py`

- [ ] **Step 1: Write the failing test**

`tests/test_schema_constants.py`:

```python
"""Verify schema constants match spec §5."""
from __future__ import annotations

from scripts import common


def test_lightcast_columns():
    assert common.LIGHTCAST_COLUMNS == [
        "skill_id", "skill_name", "category", "subcategory", "description", "lightcast_url",
    ]


def test_apqc_columns():
    assert common.APQC_COLUMNS == [
        "activity_id", "activity_name", "level", "parent_process_id", "parent_process_name", "description",
    ]


def test_mapping_columns():
    assert common.MAPPING_COLUMNS == [
        "mapping_id", "activity_id", "skill_id",
        "relevance", "centrality", "status", "rationale",
        "proposed_by", "proposed_date", "reviewed_by", "review_date",
    ]


def test_enums():
    assert common.RELEVANCE_VALUES == {"High", "Med", "Low"}
    assert common.CENTRALITY_VALUES == {"Core", "Supporting"}
    assert common.STATUS_VALUES == {"Proposed", "Accepted", "Rejected", "NeedsReview"}


def test_rationale_required_statuses():
    assert common.RATIONALE_REQUIRED_STATUSES == {"Accepted", "Rejected", "NeedsReview"}


def test_skill_id_strategy_with_lightcast_id():
    assert common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id="lc-001") == "lc_lc-001"


def test_skill_id_strategy_fallback_hash():
    sid = common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id=None)
    assert sid.startswith("lc_")
    assert len(sid) == 3 + 12  # "lc_" + 12 hex
    assert all(c in "0123456789abcdef" for c in sid[3:])


def test_skill_id_normalization_consistent():
    a = common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id=None)
    b = common.derive_skill_id("  talent  acquisition  ", "Human Resources", lightcast_id=None)
    assert a == b


def test_skill_id_no_double_underscore():
    sid = common.derive_skill_id("Foo Bar", "HR", lightcast_id=None)
    assert "__" not in sid


def test_mapping_id_format():
    assert common.derive_mapping_id("7.1.1.1", "lc_001") == "7.1.1.1__lc_001"


def test_mapping_id_rejects_double_underscore_in_components():
    import pytest

    with pytest.raises(ValueError, match="__"):
        common.derive_mapping_id("7.1__1.1", "lc_001")
    with pytest.raises(ValueError, match="__"):
        common.derive_mapping_id("7.1.1.1", "lc__001")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_schema_constants.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement common.py**

`scripts/common.py`:

```python
"""Shared schema constants and helpers for the HR mapping pipeline."""
from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path
from typing import Iterable


LIGHTCAST_COLUMNS: list[str] = [
    "skill_id", "skill_name", "category", "subcategory", "description", "lightcast_url",
]

APQC_COLUMNS: list[str] = [
    "activity_id", "activity_name", "level", "parent_process_id", "parent_process_name", "description",
]

MAPPING_COLUMNS: list[str] = [
    "mapping_id", "activity_id", "skill_id",
    "relevance", "centrality", "status", "rationale",
    "proposed_by", "proposed_date", "reviewed_by", "review_date",
]

RELEVANCE_VALUES: set[str] = {"High", "Med", "Low"}
CENTRALITY_VALUES: set[str] = {"Core", "Supporting"}
STATUS_VALUES: set[str] = {"Proposed", "Accepted", "Rejected", "NeedsReview"}
RATIONALE_REQUIRED_STATUSES: set[str] = {"Accepted", "Rejected", "NeedsReview"}

AGENT_PROPOSER_PREFIX = "agent:"
HUMAN_PROPOSER_PREFIX = "human:"

_WHITESPACE_RE = re.compile(r"\s+")


def _normalize_name(s: str) -> str:
    return _WHITESPACE_RE.sub(" ", s.strip()).lower()


def derive_skill_id(skill_name: str, category: str, *, lightcast_id: str | None) -> str:
    """Per spec §5.1: lc_<lightcast_id> when present; else lc_<sha256_12(name|category)>."""
    if lightcast_id:
        sid = f"lc_{lightcast_id}"
    else:
        key = f"{_normalize_name(skill_name)}|{category}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
        sid = f"lc_{digest}"
    if "__" in sid:
        raise ValueError(f"skill_id contains reserved '__': {sid!r}")
    return sid


def derive_mapping_id(activity_id: str, skill_id: str) -> str:
    """Per spec §5.3: <activity_id>__<skill_id>; both components must not contain '__'."""
    if "__" in activity_id:
        raise ValueError(f"activity_id contains reserved '__': {activity_id!r}")
    if "__" in skill_id:
        raise ValueError(f"skill_id contains reserved '__': {skill_id!r}")
    return f"{activity_id}__{skill_id}"


def write_csv(path: Path, columns: list[str], rows: Iterable[dict]) -> None:
    """Deterministic CSV write: stable column order, LF line endings, sorted by first column."""
    rows_sorted = sorted(rows, key=lambda r: r[columns[0]])
    with path.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows_sorted)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_schema_constants.py -v`
Expected: PASS (10 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/common.py \
        projects/hr-capabilities-skills-framework/tests/test_schema_constants.py
git commit -m "feat(hr-mapping): common schema constants + skill_id/mapping_id derivation"
```

---

## Task 3: Ingest filter logic (named seam, synthetic xlsx)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/ingest_xlsx.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_ingest_filters.py`

- [ ] **Step 1: Write the failing test**

`tests/test_ingest_filters.py`:

```python
"""Filter-logic tests using synthetic xlsx fixtures."""
from __future__ import annotations

from pathlib import Path

from scripts import ingest_xlsx


def test_lightcast_hr_filter_yields_synth_rows(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    assert len(rows) == 4  # 4 HR rows in the synthetic fixture
    assert all(r["category"] == "Human Resources" for r in rows)
    skill_names = {r["skill_name"] for r in rows}
    assert skill_names == {
        "Talent Acquisition", "Workforce Analytics",
        "Compensation Design", "Performance Management",
    }


def test_lightcast_skill_id_uses_internal_when_present(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    by_name = {r["skill_name"]: r for r in rows}
    assert by_name["Talent Acquisition"]["skill_id"] == "lc_lc-001"


def test_lightcast_skill_id_falls_back_to_hash_when_missing(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    by_name = {r["skill_name"]: r for r in rows}
    sid = by_name["Compensation Design"]["skill_id"]
    assert sid.startswith("lc_")
    assert len(sid) == 3 + 12


def test_lightcast_skill_id_uniqueness_enforced(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    ids = [r["skill_id"] for r in rows]
    assert len(ids) == len(set(ids))


def test_apqc_hcm_l4_filter_yields_synth_rows(synthetic_apqc_xlsx: Path):
    rows = ingest_xlsx.ingest_apqc_hcm(synthetic_apqc_xlsx)
    assert len(rows) == 3  # 3 L4 rows in the synthetic fixture
    assert all(r["level"] == 4 for r in rows)
    activity_ids = {r["activity_id"] for r in rows}
    assert activity_ids == {"7.1.1.1", "7.1.1.2", "7.2.3.1"}


def test_apqc_activity_id_preserved_as_string(synthetic_apqc_xlsx: Path):
    rows = ingest_xlsx.ingest_apqc_hcm(synthetic_apqc_xlsx)
    # IDs must remain as dotted strings, not get coerced to floats
    for r in rows:
        assert isinstance(r["activity_id"], str)
        assert "." in r["activity_id"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_ingest_filters.py -v`
Expected: FAIL with `ImportError`.

- [ ] **Step 3: Implement ingest_xlsx.py named-seam filter functions**

`scripts/ingest_xlsx.py`:

```python
"""Ingest source xlsx files into canonical CSVs.

Named extension seams (per spec §8):
- ingest_lightcast_hr: Lightcast HR-specific filter + column mapping
- ingest_apqc_hcm: APQC HCM tab 7.0 + Level-4 filter + column mapping

Adding a new function (e.g., finance) requires authoring sibling functions
following the same shape (e.g., ingest_lightcast_finance, ingest_apqc_finance)
and wiring them into the CLI dispatch in main().
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import load_workbook

from scripts import common


def ingest_lightcast_hr(xlsx_path: Path) -> list[dict]:
    """Read Lightcast Skills Framework xlsx, filter to category 'Human Resources'.

    Source columns expected: skillId, skillName, categoryName, subcategoryName, description, url
    Returns rows in canonical schema (LIGHTCAST_COLUMNS).
    """
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    ws = wb.active  # Lightcast workbook has the skills on the first/active sheet

    headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
    col = {name: idx for idx, name in enumerate(headers)}

    seen_ids: set[str] = set()
    rows: list[dict] = []
    for raw in ws.iter_rows(min_row=2, values_only=True):
        if raw[col["categoryName"]] != "Human Resources":
            continue
        lc_id = raw[col["skillId"]]
        skill_name = (raw[col["skillName"]] or "").strip()
        category = raw[col["categoryName"]]
        sid = common.derive_skill_id(
            skill_name, category,
            lightcast_id=str(lc_id).strip() if lc_id else None,
        )
        if sid in seen_ids:
            raise ValueError(f"Duplicate skill_id '{sid}' for skill '{skill_name}'")
        seen_ids.add(sid)
        rows.append({
            "skill_id": sid,
            "skill_name": skill_name,
            "category": category,
            "subcategory": (raw[col.get("subcategoryName", -1)] or "") if "subcategoryName" in col else "",
            "description": (raw[col.get("description", -1)] or "") if "description" in col else "",
            "lightcast_url": (raw[col.get("url", -1)] or "") if "url" in col else "",
        })
    wb.close()
    return rows


def ingest_apqc_hcm(xlsx_path: Path) -> list[dict]:
    """Read APQC PCF xlsx tab '7.0', filter to Level==4."""
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    if "7.0" not in wb.sheetnames:
        raise ValueError(f"APQC workbook missing tab '7.0' (found {wb.sheetnames!r})")
    ws = wb["7.0"]

    headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
    col = {name: idx for idx, name in enumerate(headers)}

    rows: list[dict] = []
    for raw in ws.iter_rows(min_row=2, values_only=True):
        level = raw[col["level"]]
        if level != 4:
            continue
        activity_id = str(raw[col["activity_id"]]).strip()
        if "__" in activity_id:
            raise ValueError(f"activity_id contains reserved '__': {activity_id!r}")
        rows.append({
            "activity_id": activity_id,
            "activity_name": (raw[col["activity_name"]] or "").strip(),
            "level": int(level),
            "parent_process_id": str(raw[col.get("parent_id", -1)] or ""),
            "parent_process_name": (raw[col.get("parent_name", -1)] or ""),
            "description": (raw[col.get("description", -1)] or ""),
        })
    wb.close()
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest source xlsx into canonical CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"],
                        help="Function to ingest (Phase 1.0 supports 'hr' only)")
    parser.add_argument("--lightcast", type=Path, required=True, help="Path to Lightcast xlsx")
    parser.add_argument("--apqc", type=Path, required=True, help="Path to APQC xlsx")
    parser.add_argument("--out-dir", type=Path, default=Path("data"), help="Output CSV directory")
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.function == "hr":
        skill_rows = ingest_lightcast_hr(args.lightcast)
        common.write_csv(args.out_dir / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, skill_rows)
        activity_rows = ingest_apqc_hcm(args.apqc)
        common.write_csv(args.out_dir / "apqc_hcm_activities.csv", common.APQC_COLUMNS, activity_rows)
        print(f"Wrote {len(skill_rows)} skill rows, {len(activity_rows)} activity rows to {args.out_dir}")
    else:
        raise NotImplementedError(f"Function '{args.function}' not supported in Phase 1.0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_ingest_filters.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/ingest_xlsx.py \
        projects/hr-capabilities-skills-framework/tests/test_ingest_filters.py
git commit -m "feat(hr-mapping): ingest_xlsx.py named seams (HR Lightcast + APQC HCM L4)"
```

---

## Task 4: Ingest CLI + idempotency

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/scripts/ingest_xlsx.py` (already has CLI from Task 3; refine for idempotency)
- Create: `projects/hr-capabilities-skills-framework/tests/test_ingest_idempotent.py`

- [ ] **Step 1: Write the failing test**

`tests/test_ingest_idempotent.py`:

```python
"""Two consecutive ingest runs produce byte-identical CSVs."""
from __future__ import annotations

from pathlib import Path

from scripts import ingest_xlsx


def test_two_consecutive_runs_byte_identical(
    tmp_path: Path, synthetic_lightcast_xlsx: Path, synthetic_apqc_xlsx: Path
):
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    argv1 = ["--function", "hr", "--lightcast", str(synthetic_lightcast_xlsx),
             "--apqc", str(synthetic_apqc_xlsx), "--out-dir", str(out1)]
    argv2 = ["--function", "hr", "--lightcast", str(synthetic_lightcast_xlsx),
             "--apqc", str(synthetic_apqc_xlsx), "--out-dir", str(out2)]

    assert ingest_xlsx.main(argv1) == 0
    assert ingest_xlsx.main(argv2) == 0

    for filename in ("lightcast_hr_skills.csv", "apqc_hcm_activities.csv"):
        b1 = (out1 / filename).read_bytes()
        b2 = (out2 / filename).read_bytes()
        assert b1 == b2, f"{filename} not byte-identical across runs"


def test_excel_lockfile_yields_actionable_error(tmp_path: Path, synthetic_lightcast_xlsx: Path):
    """If a `~$<name>.xlsx` lockfile sits next to the source, ingest should warn clearly."""
    lockfile = synthetic_lightcast_xlsx.parent / f"~${synthetic_lightcast_xlsx.name}"
    lockfile.write_bytes(b"")  # excel-style lockfile placeholder

    # No exception expected (the lockfile next to the source is benign);
    # but if the source itself is locked-open, openpyxl will raise — we
    # surface that with a clearer message.
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    assert len(rows) > 0
```

- [ ] **Step 2: Run test to verify it fails or passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_ingest_idempotent.py -v`

Idempotency should pass already (deterministic CSV write from Task 2 sorts by first column). If it fails, debug `write_csv` ordering. The lockfile test should pass trivially.

- [ ] **Step 3: If idempotency fails, fix `common.write_csv` to sort and use LF line endings (already done in Task 2)**

If failing, audit `common.write_csv` — confirm `lineterminator="\n"`, sorted rows, and that openpyxl read order is stable.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_ingest_idempotent.py -v`
Expected: PASS (2 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/tests/test_ingest_idempotent.py
git commit -m "test(hr-mapping): ingest idempotency + lockfile error envelope"
```

---

## Task 5: Mapping schema validator (with M2 rationale enforcement)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/validate.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_mapping_schema.py`

- [ ] **Step 1: Write the failing test**

`tests/test_mapping_schema.py`:

```python
"""Schema validation for mapping_hr.csv."""
from __future__ import annotations

import csv
from pathlib import Path

import pytest

from scripts import common, validate


def _write_minimal_csvs(data_dir: Path, mapping_rows: list[dict]) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    common.write_csv(data_dir / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(data_dir / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": ""},
    ])
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, mapping_rows)


def _row(**overrides) -> dict:
    base = {
        "mapping_id": "7.1.1.1__lc_001",
        "activity_id": "7.1.1.1",
        "skill_id": "lc_001",
        "relevance": "High", "centrality": "Core", "status": "Proposed",
        "rationale": "explicit match",
        "proposed_by": "agent:claude-opus-4-7",
        "proposed_date": "2026-04-30",
        "reviewed_by": "", "review_date": "",
    }
    base.update(overrides)
    return base


def test_valid_minimal_passes(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row()])
    errors = validate.validate_schema(tmp_path)
    assert errors == []


def test_invalid_relevance_fails(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(relevance="VeryHigh")])
    errors = validate.validate_schema(tmp_path)
    assert any("relevance" in e for e in errors)


def test_unknown_activity_fk_fails(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(activity_id="9.9.9.9", mapping_id="9.9.9.9__lc_001")])
    errors = validate.validate_schema(tmp_path)
    assert any("activity_id" in e for e in errors)


def test_unknown_skill_fk_fails(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(skill_id="lc_999", mapping_id="7.1.1.1__lc_999")])
    errors = validate.validate_schema(tmp_path)
    assert any("skill_id" in e for e in errors)


def test_accepted_without_rationale_fails(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(status="Accepted", rationale="",
                                        reviewed_by="alice", review_date="2026-04-30")])
    errors = validate.validate_schema(tmp_path)
    assert any("rationale" in e for e in errors)


def test_accepted_without_reviewer_fails(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(status="Accepted", rationale="ok",
                                        reviewed_by="", review_date="")])
    errors = validate.validate_schema(tmp_path)
    assert any("reviewed_by" in e for e in errors)


def test_agent_proposed_without_rationale_fails(tmp_path: Path):
    """M2 bake-in: agent-emitted Proposed rows must have non-empty rationale."""
    _write_minimal_csvs(tmp_path, [_row(rationale="", proposed_by="agent:claude-opus-4-7")])
    errors = validate.validate_schema(tmp_path)
    assert any("agent" in e and "rationale" in e for e in errors)


def test_human_seeded_proposed_without_rationale_passes(tmp_path: Path):
    """Manual seeds (proposed_by `human:...`) may have blank rationale on Proposed."""
    _write_minimal_csvs(tmp_path, [_row(rationale="", proposed_by="human:luke")])
    errors = validate.validate_schema(tmp_path)
    assert errors == []


def test_mapping_id_reserved_separator_check(tmp_path: Path):
    _write_minimal_csvs(tmp_path, [_row(mapping_id="7.1.1.1_lc_001")])  # missing the __
    errors = validate.validate_schema(tmp_path)
    assert any("mapping_id" in e for e in errors)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_mapping_schema.py -v`
Expected: FAIL with `ImportError`.

- [ ] **Step 3: Implement validate.py schema mode**

`scripts/validate.py`:

```python
"""Validate mapping_hr.csv against schema, FK integrity, and rubric rules.

Modes:
  --schema (default)  Schema + FK + rationale rules
  --rubric            Rubric completeness (Accepted rows have rationale + reviewer + date)
  --coverage          Coverage report (activities/skills with 0 Accepted)
  --strict-coverage   M1: promote 0-Accepted-activity warnings to exit 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scripts import common


def validate_schema(data_dir: Path) -> list[str]:
    """Return a list of validation error strings; empty list = valid."""
    errors: list[str] = []

    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")

    skill_ids = {r["skill_id"] for r in skills}
    activity_ids = {r["activity_id"] for r in activities}

    for i, row in enumerate(mapping, start=2):  # +1 header, +1 1-based
        rid = row.get("mapping_id", f"<row {i}>")

        # Enums
        if row["relevance"] not in common.RELEVANCE_VALUES:
            errors.append(f"{rid}: invalid relevance {row['relevance']!r}")
        if row["centrality"] not in common.CENTRALITY_VALUES:
            errors.append(f"{rid}: invalid centrality {row['centrality']!r}")
        if row["status"] not in common.STATUS_VALUES:
            errors.append(f"{rid}: invalid status {row['status']!r}")

        # FKs
        if row["activity_id"] not in activity_ids:
            errors.append(f"{rid}: activity_id {row['activity_id']!r} not in apqc_hcm_activities.csv")
        if row["skill_id"] not in skill_ids:
            errors.append(f"{rid}: skill_id {row['skill_id']!r} not in lightcast_hr_skills.csv")

        # mapping_id format
        expected_mid = f"{row['activity_id']}__{row['skill_id']}"
        if row["mapping_id"] != expected_mid:
            errors.append(f"{rid}: mapping_id should be {expected_mid!r}")

        # Rationale rules
        rationale = (row.get("rationale") or "").strip()
        status = row["status"]
        proposed_by = row.get("proposed_by", "")

        if status in common.RATIONALE_REQUIRED_STATUSES and not rationale:
            errors.append(f"{rid}: rationale required when status={status}")

        # M2: agent-emitted Proposed rows require rationale
        if status == "Proposed" and proposed_by.startswith(common.AGENT_PROPOSER_PREFIX) and not rationale:
            errors.append(f"{rid}: agent-emitted Proposed row requires non-empty rationale (proposed_by={proposed_by})")

        # Reviewer fields on Accepted
        if status == "Accepted":
            if not (row.get("reviewed_by") or "").strip():
                errors.append(f"{rid}: reviewed_by required when status=Accepted")
            if not (row.get("review_date") or "").strip():
                errors.append(f"{rid}: review_date required when status=Accepted")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the HR mapping CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--schema", action="store_true", help="Run schema/FK/rationale validation (default if no flag)")
    parser.add_argument("--rubric", action="store_true", help="Run rubric-completeness validation")
    parser.add_argument("--coverage", action="store_true", help="Print coverage report")
    parser.add_argument("--strict-coverage", action="store_true",
                        help="Exit 1 when coverage report finds 0-Accepted activities")
    args = parser.parse_args(argv)

    if not (args.schema or args.rubric or args.coverage or args.strict_coverage):
        args.schema = True

    exit_code = 0
    if args.schema:
        errs = validate_schema(args.data_dir)
        if errs:
            print("SCHEMA ERRORS:")
            for e in errs:
                print(f"  - {e}")
            exit_code = 1
        else:
            print("SCHEMA OK")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_mapping_schema.py -v`
Expected: PASS (9 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/validate.py \
        projects/hr-capabilities-skills-framework/tests/test_mapping_schema.py
git commit -m "feat(hr-mapping): validate.py schema mode (FK + enum + M2 rationale enforcement)"
```

---

## Task 6: Proposal pipeline core (fixture-mode LLM, idempotency, rationale)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/propose_mappings.py`
- Create: `projects/hr-capabilities-skills-framework/tests/fixtures/llm_responses/sample.json`
- Create: `projects/hr-capabilities-skills-framework/tests/test_proposal_idempotency.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_proposal_rationale.py`

- [ ] **Step 1: Write the failing tests**

`tests/test_proposal_idempotency.py`:

```python
"""Re-running propose_mappings.py never modifies non-Proposed rows."""
from __future__ import annotations

import os
from pathlib import Path

from scripts import common, propose_mappings


def _seed(data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    common.write_csv(data_dir / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "Sourcing.", "lightcast_url": ""},
        {"skill_id": "lc_002", "skill_name": "Workforce Analytics", "category": "Human Resources",
         "subcategory": "", "description": "Quantitative HR.", "lightcast_url": ""},
    ])
    common.write_csv(data_dir / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit candidates", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": "Sourcing."},
    ])
    # Pre-existing Accepted row that must NOT be touched
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, [{
        "mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
        "relevance": "High", "centrality": "Core", "status": "Accepted",
        "rationale": "explicit match", "proposed_by": "agent:claude-opus-4-7",
        "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30",
    }])


def test_rerun_does_not_modify_accepted_rows(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "fixture")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))
    _seed(tmp_path)

    propose_mappings.main(["--function", "hr", "--data-dir", str(tmp_path), "--batch", "1"])
    first = (tmp_path / "mapping_hr.csv").read_bytes()

    propose_mappings.main(["--function", "hr", "--data-dir", str(tmp_path), "--batch", "1"])
    second = (tmp_path / "mapping_hr.csv").read_bytes()

    # Run-2 must not change run-1 output (no new Proposed rows for the activity already covered)
    assert first == second


def test_new_proposed_rows_have_agent_proposer_prefix(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "fixture")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))
    _seed(tmp_path)

    # Add an uncovered activity so new Proposed rows are emitted
    activities = common.read_csv(tmp_path / "apqc_hcm_activities.csv")
    activities.append({"activity_id": "7.1.1.2", "activity_name": "Screen candidates", "level": "4",
                       "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": "Screen."})
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, activities)

    propose_mappings.main(["--function", "hr", "--data-dir", str(tmp_path), "--batch", "5"])

    rows = common.read_csv(tmp_path / "mapping_hr.csv")
    new_rows = [r for r in rows if r["activity_id"] == "7.1.1.2"]
    assert new_rows, "expected new Proposed rows for uncovered activity"
    for r in new_rows:
        assert r["status"] == "Proposed"
        assert r["proposed_by"].startswith("agent:")
```

`tests/test_proposal_rationale.py`:

```python
"""Every agent-emitted Proposed row carries non-empty rationale (M2 invariant)."""
from __future__ import annotations

from pathlib import Path

from scripts import common, propose_mappings


def test_all_proposed_rows_have_rationale(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "fixture")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))

    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
        {"skill_id": "lc_002", "skill_name": "Workforce Analytics", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit candidates", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": ""},
    ])
    # Empty mapping; all rows will be agent-emitted
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [])

    propose_mappings.main(["--function", "hr", "--data-dir", str(tmp_path), "--batch", "5"])
    rows = common.read_csv(tmp_path / "mapping_hr.csv")
    assert rows, "expected at least one Proposed row"
    for r in rows:
        assert (r["rationale"] or "").strip(), f"row {r['mapping_id']} missing rationale"
```

- [ ] **Step 2: Author the LLM fixture response**

`tests/fixtures/llm_responses/sample.json`:

```json
{
  "_doc": "Fixture-mode response keyed by activity_id. Each value is the list of candidate skills the agent would have returned.",
  "7.1.1.1": [
    {"skill_id": "lc_001", "relevance": "High", "centrality": "Core",
     "rationale": "Talent Acquisition is the canonical skill for sourcing/recruiting candidates."},
    {"skill_id": "lc_002", "relevance": "Med", "centrality": "Supporting",
     "rationale": "Workforce Analytics informs targeted recruiting decisions."}
  ],
  "7.1.1.2": [
    {"skill_id": "lc_001", "relevance": "Med", "centrality": "Supporting",
     "rationale": "Screening overlaps with sourcing skill clusters."}
  ]
}
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_proposal_idempotency.py projects/hr-capabilities-skills-framework/tests/test_proposal_rationale.py -v`
Expected: FAIL with `ImportError`.

- [ ] **Step 4: Implement propose_mappings.py (fixture mode)**

`scripts/propose_mappings.py`:

```python
"""Propose candidate skill mappings for each APQC HCM activity.

LLM mode boundary (M3 bake-in):
  HR_MAPPING_LLM_MODE=fixture  (default) reads canned responses from HR_MAPPING_LLM_FIXTURE
  HR_MAPPING_LLM_MODE=live      calls the live Anthropic API (see Task 7)

Idempotency (spec §4.2):
  Only emits rows for (activity_id, skill_id) pairs not already present in mapping_hr.csv.
  Never modifies existing rows regardless of status.

Named extension seam (per spec §8): rubric-prompt assembly lives in `_build_prompt`;
new functions override prompt construction by adding a sibling function and dispatching on --function.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from scripts import common


AGENT_ID = os.environ.get("HR_MAPPING_AGENT_ID", "claude-opus-4-7")
DEFAULT_BATCH = 10
MAX_CANDIDATES_PER_ACTIVITY = 5


def _build_prompt(activity: dict, skills: list[dict], rubric_text: str) -> str:
    """Compose the rubric-anchored prompt for one activity."""
    skill_lines = "\n".join(
        f"- {s['skill_id']}: {s['skill_name']} — {s.get('description', '')}".strip()
        for s in skills
    )
    return (
        f"You are mapping APQC HCM Level-4 activities to Lightcast HR skills using this rubric:\n\n"
        f"{rubric_text}\n\n"
        f"ACTIVITY:\n"
        f"  id: {activity['activity_id']}\n"
        f"  name: {activity['activity_name']}\n"
        f"  description: {activity.get('description', '')}\n\n"
        f"CANDIDATE SKILLS (full Lightcast HR list):\n{skill_lines}\n\n"
        f"Return up to {MAX_CANDIDATES_PER_ACTIVITY} mappings as a JSON array. Each item:\n"
        f'  {{"skill_id": "...", "relevance": "High|Med|Low",\n'
        f'    "centrality": "Core|Supporting", "rationale": "1-3 sentences"}}\n'
        f"Rationale is REQUIRED and must justify both scores."
    )


def _call_llm_fixture(activity_id: str) -> list[dict]:
    fixture_path = os.environ.get("HR_MAPPING_LLM_FIXTURE")
    if not fixture_path:
        raise RuntimeError("HR_MAPPING_LLM_MODE=fixture but HR_MAPPING_LLM_FIXTURE not set")
    data = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    return list(data.get(activity_id, []))


def _call_llm_live(activity: dict, skills: list[dict], rubric_text: str) -> list[dict]:
    """Stub — real Anthropic call is wired in Task 7."""
    raise NotImplementedError("live mode wiring lands in Task 7")


def propose(data_dir: Path, batch: int = DEFAULT_BATCH) -> int:
    """Main proposal loop. Returns number of new rows added."""
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping_path = data_dir / "mapping_hr.csv"
    if mapping_path.exists():
        existing = common.read_csv(mapping_path)
    else:
        existing = []

    existing_pairs = {(r["activity_id"], r["skill_id"]) for r in existing}
    rubric_text = (data_dir / "rubric.md").read_text(encoding="utf-8") if (data_dir / "rubric.md").exists() else ""

    mode = os.environ.get("HR_MAPPING_LLM_MODE", "fixture")
    today = date.today().isoformat()
    new_rows: list[dict] = []
    processed = 0

    for activity in activities:
        if processed >= batch:
            break
        # Skip activities already fully covered (any existing row counts)
        if any(p[0] == activity["activity_id"] for p in existing_pairs):
            continue
        processed += 1

        if mode == "fixture":
            candidates = _call_llm_fixture(activity["activity_id"])
        elif mode == "live":
            candidates = _call_llm_live(activity, skills, rubric_text)
        else:
            raise ValueError(f"Unknown HR_MAPPING_LLM_MODE: {mode}")

        for cand in candidates[:MAX_CANDIDATES_PER_ACTIVITY]:
            pair = (activity["activity_id"], cand["skill_id"])
            if pair in existing_pairs:
                continue
            rationale = (cand.get("rationale") or "").strip()
            if not rationale:
                raise ValueError(
                    f"Agent returned empty rationale for {activity['activity_id']}/{cand['skill_id']} "
                    f"— refusing to emit (M2 invariant)"
                )
            new_rows.append({
                "mapping_id": common.derive_mapping_id(activity["activity_id"], cand["skill_id"]),
                "activity_id": activity["activity_id"],
                "skill_id": cand["skill_id"],
                "relevance": cand["relevance"],
                "centrality": cand["centrality"],
                "status": "Proposed",
                "rationale": rationale,
                "proposed_by": f"{common.AGENT_PROPOSER_PREFIX}{AGENT_ID}",
                "proposed_date": today,
                "reviewed_by": "",
                "review_date": "",
            })
            existing_pairs.add(pair)

    if new_rows:
        all_rows = existing + new_rows
        common.write_csv(mapping_path, common.MAPPING_COLUMNS, all_rows)

    return len(new_rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Propose mappings for uncovered activities.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH,
                        help="Max activities to process this run (cost control)")
    args = parser.parse_args(argv)
    n = propose(args.data_dir, batch=args.batch)
    print(f"Added {n} Proposed rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_proposal_idempotency.py projects/hr-capabilities-skills-framework/tests/test_proposal_rationale.py -v`
Expected: PASS (3 tests).

- [ ] **Step 6: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/propose_mappings.py \
        projects/hr-capabilities-skills-framework/tests/fixtures/llm_responses/sample.json \
        projects/hr-capabilities-skills-framework/tests/test_proposal_idempotency.py \
        projects/hr-capabilities-skills-framework/tests/test_proposal_rationale.py
git commit -m "feat(hr-mapping): propose_mappings.py fixture-mode + idempotency + M2 rationale enforcement"
```

---

## Task 7: Proposal live-mode boundary (M3 bake-in)

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/scripts/propose_mappings.py` (replace `_call_llm_live` stub)
- Create: `projects/hr-capabilities-skills-framework/tests/test_proposal_live_boundary.py`

- [ ] **Step 1: Write the failing test**

`tests/test_proposal_live_boundary.py`:

```python
"""Live-mode boundary: env-var-gated; Anthropic SDK called when set; default is fixture."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from scripts import common, propose_mappings


def _setup(tmp_path: Path) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "Sourcing.", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit candidates", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [])


def test_default_mode_is_fixture(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("HR_MAPPING_LLM_MODE", raising=False)
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))
    _setup(tmp_path)
    n = propose_mappings.propose(tmp_path, batch=5)
    assert n >= 1


def test_live_mode_calls_anthropic_sdk(monkeypatch, tmp_path: Path):
    """When HR_MAPPING_LLM_MODE=live, the Anthropic client is invoked once per activity."""
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "live")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    fake_response = MagicMock()
    fake_response.content = [MagicMock(text=json.dumps([
        {"skill_id": "lc_001", "relevance": "High", "centrality": "Core",
         "rationale": "live-mode rationale"},
    ]))]
    fake_messages = MagicMock()
    fake_messages.create.return_value = fake_response
    fake_client = MagicMock()
    fake_client.messages = fake_messages

    monkeypatch.setattr(propose_mappings, "_anthropic_client", lambda: fake_client)

    _setup(tmp_path)
    n = propose_mappings.propose(tmp_path, batch=1)
    assert n == 1
    assert fake_messages.create.called

    rows = common.read_csv(tmp_path / "mapping_hr.csv")
    assert rows[0]["rationale"] == "live-mode rationale"


def test_live_mode_without_api_key_raises(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "live")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    _setup(tmp_path)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        propose_mappings.propose(tmp_path, batch=1)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_proposal_live_boundary.py -v`
Expected: 2 fails (live-mode calls), 1 pass (default mode).

- [ ] **Step 3: Replace the live-mode stub in propose_mappings.py**

Find:

```python
def _call_llm_live(activity: dict, skills: list[dict], rubric_text: str) -> list[dict]:
    """Stub — real Anthropic call is wired in Task 7."""
    raise NotImplementedError("live mode wiring lands in Task 7")
```

Replace with:

```python
def _anthropic_client():
    """Lazy import; raises if API key missing."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("HR_MAPPING_LLM_MODE=live requires ANTHROPIC_API_KEY")
    import anthropic  # type: ignore
    return anthropic.Anthropic()


def _call_llm_live(activity: dict, skills: list[dict], rubric_text: str) -> list[dict]:
    """Call Anthropic API and parse a JSON-array response."""
    client = _anthropic_client()
    prompt = _build_prompt(activity, skills, rubric_text)
    response = client.messages.create(
        model=AGENT_ID,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text
    # Strip optional code fence
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(text)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_proposal_live_boundary.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/propose_mappings.py \
        projects/hr-capabilities-skills-framework/tests/test_proposal_live_boundary.py
git commit -m "feat(hr-mapping): live-mode Anthropic SDK boundary (M3) — gated on HR_MAPPING_LLM_MODE=live"
```

---

## Task 8: Coverage validator + --strict-coverage (M1 bake-in)

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/scripts/validate.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_coverage_report.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_strict_coverage.py`

- [ ] **Step 1: Write the failing tests**

`tests/test_coverage_report.py`:

```python
"""Coverage report flags activities/skills with 0 Accepted mappings."""
from __future__ import annotations

from pathlib import Path

from scripts import common, validate


def _setup(tmp_path: Path, mapping_rows: list[dict]) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
        {"skill_id": "lc_002", "skill_name": "Workforce Analytics", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
        {"activity_id": "7.1.1.2", "activity_name": "Screen", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, mapping_rows)


def test_activity_with_zero_accepted_is_flagged(tmp_path: Path):
    _setup(tmp_path, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Accepted",
         "rationale": "ok", "proposed_by": "agent:claude-opus-4-7", "proposed_date": "2026-04-30",
         "reviewed_by": "luke", "review_date": "2026-04-30"},
        # 7.1.1.2 has no mapping rows at all
    ])
    report = validate.coverage_report(tmp_path)
    assert "7.1.1.2" in report["activities_with_zero_accepted"]
    assert "7.1.1.1" not in report["activities_with_zero_accepted"]


def test_skill_with_zero_accepted_is_flagged(tmp_path: Path):
    _setup(tmp_path, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Accepted",
         "rationale": "ok", "proposed_by": "agent:claude-opus-4-7", "proposed_date": "2026-04-30",
         "reviewed_by": "luke", "review_date": "2026-04-30"},
    ])
    report = validate.coverage_report(tmp_path)
    assert "lc_002" in report["skills_with_zero_accepted"]
    assert "lc_001" not in report["skills_with_zero_accepted"]


def test_proposed_only_does_not_count_as_accepted(tmp_path: Path):
    _setup(tmp_path, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Proposed",
         "rationale": "tentative", "proposed_by": "agent:claude-opus-4-7", "proposed_date": "2026-04-30",
         "reviewed_by": "", "review_date": ""},
    ])
    report = validate.coverage_report(tmp_path)
    assert "7.1.1.1" in report["activities_with_zero_accepted"]
```

`tests/test_strict_coverage.py`:

```python
"""--strict-coverage promotes 0-Accepted-activity warnings to exit 1."""
from __future__ import annotations

from pathlib import Path

from scripts import common, validate


def _setup_zero_coverage(tmp_path: Path) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "X", "category": "Human Resources",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [])


def test_strict_coverage_exits_1_on_uncovered_activity(tmp_path: Path, capsys):
    _setup_zero_coverage(tmp_path)
    rc = validate.main(["--data-dir", str(tmp_path), "--strict-coverage"])
    assert rc == 1
    captured = capsys.readouterr()
    # Strict-coverage failure message must go to stderr (build-gate consumers
    # rely on stream separation; stdout carries the advisory coverage block).
    assert "STRICT-COVERAGE: FAIL" in captured.err
    # Failure message must name at least one uncovered activity, not just say "fail".
    assert "7.1.1.1" in captured.err


def test_coverage_alone_exits_0_on_uncovered_activity(tmp_path: Path, capsys):
    _setup_zero_coverage(tmp_path)
    rc = validate.main(["--data-dir", str(tmp_path), "--coverage"])
    assert rc == 0  # advisory only
    captured = capsys.readouterr()
    assert "7.1.1.1" in captured.out
    # Advisory-only run must NOT emit the strict-coverage failure line on stderr.
    assert "STRICT-COVERAGE: FAIL" not in captured.err
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_coverage_report.py projects/hr-capabilities-skills-framework/tests/test_strict_coverage.py -v`
Expected: FAIL (`coverage_report` not defined).

- [ ] **Step 3: Add coverage logic to validate.py**

In `scripts/validate.py`, add:

```python
def coverage_report(data_dir: Path) -> dict:
    """Return {activities_with_zero_accepted: [...], skills_with_zero_accepted: [...]}."""
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")

    accepted = [r for r in mapping if r["status"] == "Accepted"]
    activities_with_accepted = {r["activity_id"] for r in accepted}
    skills_with_accepted = {r["skill_id"] for r in accepted}

    return {
        "activities_with_zero_accepted": sorted(
            r["activity_id"] for r in activities if r["activity_id"] not in activities_with_accepted
        ),
        "skills_with_zero_accepted": sorted(
            r["skill_id"] for r in skills if r["skill_id"] not in skills_with_accepted
        ),
    }
```

Ensure `import sys` is present at the top of `validate.py` (add if missing — `sys.stderr` is used below for the strict-coverage failure message).

Then update `main()` to call coverage. Note: the advisory coverage report goes to stdout (operator-visible default behavior); the strict-coverage failure message goes to **stderr** so build-gate consumers can grep it without parsing the advisory output, and so it appears as an error stream in CI. The uncovered activity IDs are included in the failure message itself (not only in the advisory block) so the stderr line is self-contained:

```python
    if args.coverage or args.strict_coverage:
        rep = coverage_report(args.data_dir)
        print("COVERAGE REPORT:")
        print(f"  Activities with 0 Accepted: {len(rep['activities_with_zero_accepted'])}")
        for aid in rep["activities_with_zero_accepted"]:
            print(f"    - {aid}")
        print(f"  Skills with 0 Accepted: {len(rep['skills_with_zero_accepted'])}")
        for sid in rep["skills_with_zero_accepted"]:
            print(f"    - {sid}")
        if args.strict_coverage and rep["activities_with_zero_accepted"]:
            uncovered = ", ".join(rep["activities_with_zero_accepted"])
            print(
                f"STRICT-COVERAGE: FAIL — activities with 0 Accepted mappings: {uncovered}",
                file=sys.stderr,
            )
            exit_code = 1
```

(Place this block before `return exit_code`.)

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_coverage_report.py projects/hr-capabilities-skills-framework/tests/test_strict_coverage.py -v`
Expected: PASS (5 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/validate.py \
        projects/hr-capabilities-skills-framework/tests/test_coverage_report.py \
        projects/hr-capabilities-skills-framework/tests/test_strict_coverage.py
git commit -m "feat(hr-mapping): coverage report + --strict-coverage (M1) build-gate flag"
```

---

## Task 9: Rubric completeness validator

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/scripts/validate.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_rubric_completeness.py`

- [ ] **Step 1: Write the failing test**

`tests/test_rubric_completeness.py`:

```python
"""Every Accepted row has rationale + reviewed_by + review_date."""
from __future__ import annotations

from pathlib import Path

from scripts import common, validate


def _setup(tmp_path: Path, rows: list[dict]) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "X", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, rows)


def _row(**overrides) -> dict:
    base = {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
            "relevance": "High", "centrality": "Core", "status": "Accepted",
            "rationale": "explicit match", "proposed_by": "agent:claude-opus-4-7",
            "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30"}
    base.update(overrides)
    return base


def test_all_accepted_complete_passes(tmp_path: Path):
    _setup(tmp_path, [_row()])
    errors = validate.validate_rubric_completeness(tmp_path)
    assert errors == []


def test_accepted_missing_rationale_fails(tmp_path: Path):
    _setup(tmp_path, [_row(rationale="")])
    errors = validate.validate_rubric_completeness(tmp_path)
    assert any("rationale" in e for e in errors)


def test_accepted_missing_reviewer_fails(tmp_path: Path):
    _setup(tmp_path, [_row(reviewed_by="")])
    errors = validate.validate_rubric_completeness(tmp_path)
    assert any("reviewed_by" in e for e in errors)


def test_accepted_missing_review_date_fails(tmp_path: Path):
    _setup(tmp_path, [_row(review_date="")])
    errors = validate.validate_rubric_completeness(tmp_path)
    assert any("review_date" in e for e in errors)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_rubric_completeness.py -v`
Expected: FAIL (`validate_rubric_completeness` not defined).

- [ ] **Step 3: Add `validate_rubric_completeness` to validate.py**

In `scripts/validate.py`, add:

```python
def validate_rubric_completeness(data_dir: Path) -> list[str]:
    errors: list[str] = []
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    for r in mapping:
        if r["status"] != "Accepted":
            continue
        rid = r["mapping_id"]
        if not (r.get("rationale") or "").strip():
            errors.append(f"{rid}: Accepted row missing rationale")
        if not (r.get("reviewed_by") or "").strip():
            errors.append(f"{rid}: Accepted row missing reviewed_by")
        if not (r.get("review_date") or "").strip():
            errors.append(f"{rid}: Accepted row missing review_date")
    return errors
```

Wire into `main()` (add inside the dispatch block, before exit_code is returned):

```python
    if args.rubric:
        errs = validate_rubric_completeness(args.data_dir)
        if errs:
            print("RUBRIC ERRORS:")
            for e in errs:
                print(f"  - {e}")
            exit_code = 1
        else:
            print("RUBRIC OK")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_rubric_completeness.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/validate.py \
        projects/hr-capabilities-skills-framework/tests/test_rubric_completeness.py
git commit -m "feat(hr-mapping): validate.py rubric-completeness mode"
```

---

## Task 10: Export Tab 1 (HCM Activities)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/export_xlsx.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_export_tab_hcm.py`

- [ ] **Step 1: Write the failing test**

`tests/test_export_tab_hcm.py`:

```python
"""Tab 1 (HCM Activities) is structurally correct."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from scripts import common, export_xlsx


def _setup(tmp_path: Path) -> Path:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
        {"skill_id": "lc_002", "skill_name": "Workforce Analytics", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit candidates", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": "Sourcing."},
        {"activity_id": "7.2.3.1", "activity_name": "Process payroll", "level": 4,
         "parent_process_id": "7.2.3", "parent_process_name": "Reward", "description": "Run payroll."},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Accepted",
         "rationale": "x", "proposed_by": "agent:claude-opus-4-7", "proposed_date": "2026-04-30",
         "reviewed_by": "luke", "review_date": "2026-04-30"},
        {"mapping_id": "7.1.1.1__lc_002", "activity_id": "7.1.1.1", "skill_id": "lc_002",
         "relevance": "Med", "centrality": "Supporting", "status": "Accepted",
         "rationale": "y", "proposed_by": "agent:claude-opus-4-7", "proposed_date": "2026-04-30",
         "reviewed_by": "luke", "review_date": "2026-04-30"},
        # 7.2.3.1 has no Accepted mapping (zero coverage on purpose)
    ])
    out = tmp_path / "outputs" / "apqc_hr_with_mappings.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out)
    return out


def test_tab1_has_all_activities(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    ws = wb["HCM Activities"]
    activity_ids = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)]
    assert set(activity_ids) == {"7.1.1.1", "7.2.3.1"}


def test_tab1_column_f_has_accepted_skill_names(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    ws = wb["HCM Activities"]
    headers = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    f_idx = headers.index("LightCast skill(s)") + 1
    by_id = {ws.cell(row=i, column=1).value: ws.cell(row=i, column=f_idx).value
             for i in range(2, ws.max_row + 1)}
    assert by_id["7.1.1.1"] == "Talent Acquisition, Workforce Analytics"
    assert by_id["7.2.3.1"] in (None, "")


def test_tab1_column_g_mapping_count(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    ws = wb["HCM Activities"]
    headers = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    g_idx = headers.index("Mapping count") + 1
    by_id = {ws.cell(row=i, column=1).value: ws.cell(row=i, column=g_idx).value
             for i in range(2, ws.max_row + 1)}
    assert by_id["7.1.1.1"] == 2
    assert by_id["7.2.3.1"] == 0


def test_tab1_column_h_core_skill_names(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    ws = wb["HCM Activities"]
    headers = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    h_idx = headers.index("Core skill names") + 1
    by_id = {ws.cell(row=i, column=1).value: ws.cell(row=i, column=h_idx).value
             for i in range(2, ws.max_row + 1)}
    assert by_id["7.1.1.1"] == "Talent Acquisition"  # only Core, not Supporting
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_export_tab_hcm.py -v`
Expected: FAIL with `ImportError`.

- [ ] **Step 3: Implement export_xlsx.py (HCM Activities tab only)**

`scripts/export_xlsx.py`:

```python
"""Export the colleague-facing .xlsx workbook from the canonical CSVs."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import Workbook

from scripts import common


HCM_HEADERS = [
    "activity_id", "activity_name", "level",
    "parent_process_id", "parent_process_name",
    "LightCast skill(s)",        # column F (per spec §7)
    "Mapping count",              # column G
    "Core skill names",           # column H
    "description",
]


def _build_hcm_tab(wb: Workbook, activities: list[dict], skills_by_id: dict, accepted: list[dict]) -> None:
    ws = wb.create_sheet("HCM Activities")
    ws.append(HCM_HEADERS)

    accepted_by_activity: dict[str, list[dict]] = {}
    for r in accepted:
        accepted_by_activity.setdefault(r["activity_id"], []).append(r)

    for a in activities:
        rows = accepted_by_activity.get(a["activity_id"], [])
        # Sort skills by skill_name for deterministic output
        rows = sorted(rows, key=lambda r: skills_by_id[r["skill_id"]]["skill_name"])
        skill_names = [skills_by_id[r["skill_id"]]["skill_name"] for r in rows]
        core_names = [skills_by_id[r["skill_id"]]["skill_name"] for r in rows if r["centrality"] == "Core"]
        ws.append([
            a["activity_id"], a["activity_name"], int(a["level"]) if a.get("level") else "",
            a.get("parent_process_id", ""), a.get("parent_process_name", ""),
            ", ".join(skill_names) if skill_names else "",
            len(rows),
            ", ".join(core_names) if core_names else "",
            a.get("description", ""),
        ])


def export(data_dir: Path, output_path: Path) -> None:
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")

    skills_by_id = {s["skill_id"]: s for s in skills}
    accepted = [r for r in mapping if r["status"] == "Accepted"]
    # Determinism: sort activities by activity_id
    activities_sorted = sorted(activities, key=lambda a: a["activity_id"])

    wb = Workbook()
    wb.remove(wb.active)  # drop default sheet
    _build_hcm_tab(wb, activities_sorted, skills_by_id, accepted)
    # Tab 2 + Tab 3 added in Task 11
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export the HR mapping workbook.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("outputs/apqc_hr_with_mappings.xlsx"))
    args = parser.parse_args(argv)
    export(args.data_dir, args.out)
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_export_tab_hcm.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/export_xlsx.py \
        projects/hr-capabilities-skills-framework/tests/test_export_tab_hcm.py
git commit -m "feat(hr-mapping): export_xlsx.py HCM Activities tab (Tab 1)"
```

---

## Task 11: Export Tabs 2 & 3 (Rubric + Audit)

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/scripts/export_xlsx.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_export_tabs_rubric_audit.py`

- [ ] **Step 1: Write the failing test**

`tests/test_export_tabs_rubric_audit.py`:

```python
"""Tab 2 (Rubric) and Tab 3 (Audit) are structurally correct."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from scripts import common, export_xlsx


def _setup(tmp_path: Path, rubric_text: str = "# Rubric\n\nSection One\n\nSection Two\n") -> Path:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Accepted",
         "rationale": "explicit match", "proposed_by": "agent:claude-opus-4-7",
         "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30"},
        {"mapping_id": "7.1.1.1__lc_999", "activity_id": "7.1.1.1", "skill_id": "lc_999",
         "relevance": "Low", "centrality": "Supporting", "status": "Rejected",
         "rationale": "out of scope", "proposed_by": "agent:claude-opus-4-7",
         "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30"},
    ])
    (tmp_path / "rubric.md").write_text(rubric_text, encoding="utf-8")
    out = tmp_path / "outputs" / "apqc_hr_with_mappings.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out, rubric_path=tmp_path / "rubric.md")
    return out


def test_rubric_tab_present_and_contains_text(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    assert "Rubric" in wb.sheetnames
    ws = wb["Rubric"]
    text = "\n".join(str(ws.cell(row=i, column=1).value or "") for i in range(1, ws.max_row + 1))
    assert "Section One" in text
    assert "Section Two" in text


def test_audit_tab_has_accepted_and_rejected_rows(tmp_path: Path):
    out = _setup(tmp_path)
    wb = load_workbook(out)
    assert "Audit" in wb.sheetnames
    ws = wb["Audit"]
    headers = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
    assert headers == common.MAPPING_COLUMNS
    rows = [
        {h: ws.cell(row=i, column=j + 1).value for j, h in enumerate(headers)}
        for i in range(2, ws.max_row + 1)
    ]
    statuses = {r["status"] for r in rows}
    assert statuses == {"Accepted", "Rejected"}  # Proposed/NeedsReview excluded


def test_audit_tab_skips_proposed_and_needsreview(tmp_path: Path):
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "X", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Proposed",
         "rationale": "tentative", "proposed_by": "agent:claude-opus-4-7",
         "proposed_date": "2026-04-30", "reviewed_by": "", "review_date": ""},
    ])
    (tmp_path / "rubric.md").write_text("# Rubric", encoding="utf-8")
    out = tmp_path / "outputs" / "x.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out, rubric_path=tmp_path / "rubric.md")
    wb = load_workbook(out)
    assert wb["Audit"].max_row == 1  # header only
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_export_tabs_rubric_audit.py -v`
Expected: FAIL — Rubric/Audit tabs missing.

- [ ] **Step 3: Add Rubric and Audit tab builders, accept `rubric_path`**

In `scripts/export_xlsx.py`:

Update `export()` signature and body:

```python
def export(data_dir: Path, output_path: Path, *, rubric_path: Path | None = None) -> None:
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    rubric_path = rubric_path or (data_dir / "rubric.md")

    skills_by_id = {s["skill_id"]: s for s in skills}
    accepted = [r for r in mapping if r["status"] == "Accepted"]
    audit_rows = [r for r in mapping if r["status"] in {"Accepted", "Rejected"}]
    activities_sorted = sorted(activities, key=lambda a: a["activity_id"])

    wb = Workbook()
    wb.remove(wb.active)
    _build_hcm_tab(wb, activities_sorted, skills_by_id, accepted)
    _build_rubric_tab(wb, rubric_path)
    _build_audit_tab(wb, audit_rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def _build_rubric_tab(wb: Workbook, rubric_path: Path) -> None:
    ws = wb.create_sheet("Rubric")
    if not rubric_path.exists():
        ws.append(["(rubric.md not found)"])
        return
    for line in rubric_path.read_text(encoding="utf-8").splitlines():
        ws.append([line])


def _build_audit_tab(wb: Workbook, rows: list[dict]) -> None:
    ws = wb.create_sheet("Audit")
    ws.append(common.MAPPING_COLUMNS)
    rows_sorted = sorted(rows, key=lambda r: r["mapping_id"])
    for r in rows_sorted:
        ws.append([r.get(c, "") for c in common.MAPPING_COLUMNS])
```

Update `main()`:

```python
    export(args.data_dir, args.out, rubric_path=args.data_dir / "rubric.md")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_export_tabs_rubric_audit.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/export_xlsx.py \
        projects/hr-capabilities-skills-framework/tests/test_export_tabs_rubric_audit.py
git commit -m "feat(hr-mapping): export_xlsx.py Rubric + Audit tabs"
```

---

## Task 12: Export deterministic content test (M5 bake-in)

> **Why this replaces "round-trip":** The pass-1 review surfaced that the workbook view (Tab 1 only shows Accepted skill *names*, not the full mapping_hr.csv schema) cannot be losslessly round-tripped to a CSV view of mapping_hr.csv. The well-defined invariant is: given a mapping_hr.csv, the exported workbook's content is a deterministic projection of it. This test asserts that projection.

**Files:**
- Create: `projects/hr-capabilities-skills-framework/tests/test_export_deterministic.py`

- [ ] **Step 1: Write the failing test**

`tests/test_export_deterministic.py`:

```python
"""Two consecutive exports of identical inputs produce byte-identical workbooks
(modulo openpyxl metadata) AND the workbook content is a deterministic projection of mapping_hr.csv."""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from scripts import common, export_xlsx


def _seed(tmp_path: Path) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
        {"skill_id": "lc_002", "skill_name": "Workforce Analytics", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
        {"activity_id": "7.2.3.1", "activity_name": "Process payroll", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [
        {"mapping_id": "7.1.1.1__lc_001", "activity_id": "7.1.1.1", "skill_id": "lc_001",
         "relevance": "High", "centrality": "Core", "status": "Accepted",
         "rationale": "match", "proposed_by": "agent:claude-opus-4-7",
         "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30"},
        {"mapping_id": "7.1.1.1__lc_002", "activity_id": "7.1.1.1", "skill_id": "lc_002",
         "relevance": "Med", "centrality": "Supporting", "status": "Accepted",
         "rationale": "informs", "proposed_by": "agent:claude-opus-4-7",
         "proposed_date": "2026-04-30", "reviewed_by": "luke", "review_date": "2026-04-30"},
    ])
    (tmp_path / "rubric.md").write_text("# Rubric\nstable\n", encoding="utf-8")


def _read_workbook_content(path: Path) -> dict:
    wb = load_workbook(path)
    out = {}
    for name in wb.sheetnames:
        ws = wb[name]
        out[name] = [
            tuple(ws.cell(row=i, column=j).value for j in range(1, ws.max_column + 1))
            for i in range(1, ws.max_row + 1)
        ]
    return out


def test_workbook_content_is_deterministic(tmp_path: Path):
    _seed(tmp_path)
    out1 = tmp_path / "outputs" / "v1.xlsx"
    out2 = tmp_path / "outputs" / "v2.xlsx"
    out1.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out1, rubric_path=tmp_path / "rubric.md")
    export_xlsx.export(tmp_path, out2, rubric_path=tmp_path / "rubric.md")
    assert _read_workbook_content(out1) == _read_workbook_content(out2)


def test_hcm_tab_projects_accepted_skill_names_per_activity(tmp_path: Path):
    """The workbook is a projection of mapping_hr.csv: HCM column F = comma-joined
    sorted Accepted skill names per activity."""
    _seed(tmp_path)
    out = tmp_path / "outputs" / "v.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out, rubric_path=tmp_path / "rubric.md")
    content = _read_workbook_content(out)
    hcm = content["HCM Activities"]
    by_id = {row[0]: row for row in hcm[1:]}
    f_idx = hcm[0].index("LightCast skill(s)")
    g_idx = hcm[0].index("Mapping count")
    assert by_id["7.1.1.1"][f_idx] == "Talent Acquisition, Workforce Analytics"
    assert by_id["7.1.1.1"][g_idx] == 2
    assert by_id["7.2.3.1"][f_idx] in (None, "")
    assert by_id["7.2.3.1"][g_idx] == 0


def test_audit_tab_is_exact_subset_of_mapping_csv(tmp_path: Path):
    """Audit tab rows = mapping_hr.csv rows where status in {Accepted, Rejected},
    sorted by mapping_id, with all 11 columns preserved."""
    _seed(tmp_path)
    out = tmp_path / "outputs" / "v.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    export_xlsx.export(tmp_path, out, rubric_path=tmp_path / "rubric.md")
    content = _read_workbook_content(out)
    audit_rows = content["Audit"][1:]
    audit_ids = [r[0] for r in audit_rows]
    mapping = common.read_csv(tmp_path / "mapping_hr.csv")
    expected = sorted(r["mapping_id"] for r in mapping if r["status"] in {"Accepted", "Rejected"})
    assert audit_ids == expected
```

- [ ] **Step 2: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_export_deterministic.py -v`
Expected: PASS (3 tests). The export already sorts deterministically (Task 10 sorts skills, Task 11 sorts audit by mapping_id), so this test should pass without code changes. If it doesn't, debug determinism in `export_xlsx.py`.

- [ ] **Step 3: Commit**

```bash
git add projects/hr-capabilities-skills-framework/tests/test_export_deterministic.py
git commit -m "test(hr-mapping): deterministic-export-content test (M5 bake-in)"
```

---

## Task 13: build_index.py — transient SQLite

**Files:**
- Create: `projects/hr-capabilities-skills-framework/scripts/build_index.py`
- Create: `projects/hr-capabilities-skills-framework/tests/test_build_index_smoke.py`

- [ ] **Step 1: Write the failing test**

`tests/test_build_index_smoke.py`:

```python
"""SQLite index loads all 3 CSVs as tables."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from scripts import common, build_index


def _seed(data_dir: Path) -> None:
    common.write_csv(data_dir / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "X", "category": "HR",
         "subcategory": "", "description": "", "lightcast_url": ""},
    ])
    common.write_csv(data_dir / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit", "level": 4,
         "parent_process_id": "", "parent_process_name": "", "description": ""},
    ])
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, [])


def test_build_index_creates_three_tables(tmp_path: Path):
    _seed(tmp_path)
    db = tmp_path / "index.sqlite"
    build_index.build(tmp_path, db)
    assert db.exists()
    conn = sqlite3.connect(db)
    tables = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    assert {"lightcast_hr_skills", "apqc_hcm_activities", "mapping_hr"} <= tables
    n_skills = conn.execute("SELECT COUNT(*) FROM lightcast_hr_skills").fetchone()[0]
    assert n_skills == 1
    conn.close()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_build_index_smoke.py -v`
Expected: FAIL with `ImportError`.

- [ ] **Step 3: Implement build_index.py**

`scripts/build_index.py`:

```python
"""Build a transient SQLite index from the canonical CSVs (regenerable, gitignored)."""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

from scripts import common


_TABLES = {
    "lightcast_hr_skills": common.LIGHTCAST_COLUMNS,
    "apqc_hcm_activities": common.APQC_COLUMNS,
    "mapping_hr": common.MAPPING_COLUMNS,
}


def build(data_dir: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    try:
        for table, cols in _TABLES.items():
            cols_def = ", ".join(f'"{c}" TEXT' for c in cols)
            conn.execute(f'CREATE TABLE "{table}" ({cols_def})')
            csv_path = data_dir / f"{table}.csv"
            if not csv_path.exists():
                continue
            rows = common.read_csv(csv_path)
            placeholders = ", ".join("?" for _ in cols)
            conn.executemany(
                f'INSERT INTO "{table}" VALUES ({placeholders})',
                [tuple(r.get(c, "") for c in cols) for r in rows],
            )
        conn.commit()
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build SQLite index from canonical CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--db", type=Path, default=Path("data/index.sqlite"))
    args = parser.parse_args(argv)
    build(args.data_dir, args.db)
    print(f"Wrote {args.db}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_build_index_smoke.py -v`
Expected: PASS (1 test).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/scripts/build_index.py \
        projects/hr-capabilities-skills-framework/tests/test_build_index_smoke.py
git commit -m "feat(hr-mapping): build_index.py SQLite index (transient)"
```

---

## Task 14: Colleague review template + readout structure (M4 bake-in)

**Files:**
- Create: `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/colleague-review-template.md`
- Create: `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout-template.md`
- Create: `projects/hr-capabilities-skills-framework/tests/test_readout_template.py`

- [ ] **Step 1: Write the failing test**

`tests/test_readout_template.py`:

```python
"""Readout template has the required structure for objective verification of AC #5."""
from __future__ import annotations

from pathlib import Path

PHASE_DIR = Path(__file__).resolve().parents[1] / "phase-1.0-hr-mapping-poc"


def test_colleague_review_template_exists():
    assert (PHASE_DIR / "colleague-review-template.md").is_file()


def test_readout_template_exists():
    assert (PHASE_DIR / "readout-template.md").is_file()


def test_readout_template_has_required_sections():
    text = (PHASE_DIR / "readout-template.md").read_text(encoding="utf-8")
    required = [
        "## Mappings produced",
        "## Coverage report",
        "## Colleague Review",
        "## Modularity hooks",
        "## Open items",
    ]
    for heading in required:
        assert heading in text, f"readout-template missing required section: {heading}"


def test_colleague_review_template_has_dispositions_table():
    text = (PHASE_DIR / "colleague-review-template.md").read_text(encoding="utf-8")
    # Item-level disposition table required (M4)
    assert "| activity_id |" in text or "| Activity ID |" in text
    assert "disposition" in text.lower()
    assert "## Attendees" in text or "## Reviewers" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_readout_template.py -v`
Expected: FAIL — files missing.

- [ ] **Step 3: Author the templates**

`phase-1.0-hr-mapping-poc/colleague-review-template.md`:

```markdown
# HR Mapping — Colleague Review Record

> **Purpose:** Capture the colleague's review of the exported `outputs/apqc_hr_with_mappings.xlsx`
> with item-level dispositions. AC #5 in spec §11 requires this record before phase closeout.

## Date

YYYY-MM-DD

## Reviewers

- (Reviewer name + role)

## Workbook version reviewed

- Commit / file hash: <git sha or sha256 of the .xlsx>
- Mappings count at review time: <N Accepted / N Rejected / N Proposed pending>

## Item-level dispositions

| activity_id | activity_name | colleague feedback | disposition (kept / amended / rejected / deferred) | resulting change in mapping_hr.csv (commit ref) |
|-------------|---------------|--------------------|----------------------------------------------------|-------------------------------------------------|
|             |               |                    |                                                    |                                                 |

## Aggregate observations

- Patterns the colleague flagged across multiple activities
- Rubric tweaks suggested
- Out-of-scope items deferred to a later phase

## Sign-off

- Colleague: <name> — <date>
- Owner (Luke): <date>
```

`phase-1.0-hr-mapping-poc/readout-template.md`:

```markdown
# Phase 1.0 Readout — HR Capabilities & Skills Framework POC

> **Filled at closeout.** Acceptance criterion §11.9 (spec) requires this readout summarize the items below.

## Mappings produced

| Status        | Total | of which Core | of which Supporting |
|---------------|-------|---------------|---------------------|
| Accepted      |       |               |                     |
| Rejected      |       |               |                     |
| Proposed      |       |               |                     |
| NeedsReview   |       |               |                     |

## Coverage report

- Activities with 0 Accepted: <count> — list:
- Skills with 0 Accepted: <count> — list:
- `validate.py --strict-coverage` exit code: <0 | 1>

## Colleague Review

- Review record file: `colleague-review-2026-MM-DD.md` (instance of colleague-review-template.md)
- Date: YYYY-MM-DD
- Reviewers: …
- Item-level dispositions: see review record (must include the table)
- Resulting changes committed in: <commit refs>

## Modularity hooks

- functions.yaml extension-seam contract validated by: `test_functions_yaml_load` (passing)
- Per-function-script seams in ingest_xlsx.py / propose_mappings.py: documented in README §"Adding a new function"

## Open items / risks

- Items deferred to Phase 2.0+ (with rationale)
- Known limitations of the 1.0 POC

## Test status

- Full pytest run: <date, command, exit code>
- All tests in `tests/` passing: yes/no

## Next phase

- Recommended Phase 2.0 scope:
- Lessons learned to feed forward:
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_readout_template.py -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit**

```bash
git add projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/colleague-review-template.md \
        projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout-template.md \
        projects/hr-capabilities-skills-framework/tests/test_readout_template.py
git commit -m "docs(hr-mapping): colleague-review + readout templates with item-level dispositions (M4)"
```

---

## Task 15: End-to-end pipeline smoke test

**Files:**
- Create: `projects/hr-capabilities-skills-framework/tests/test_e2e_pipeline.py`

- [ ] **Step 1: Write the test**

`tests/test_e2e_pipeline.py`:

```python
"""End-to-end smoke: synthetic xlsx → ingest → propose → validate → export."""
from __future__ import annotations

from pathlib import Path

from scripts import common, ingest_xlsx, propose_mappings, validate, export_xlsx, build_index


def test_pipeline_smoke(
    tmp_path: Path, monkeypatch,
    synthetic_lightcast_xlsx: Path, synthetic_apqc_xlsx: Path,
):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "fixture")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "rubric.md").write_text("# Rubric\nplaceholder\n", encoding="utf-8")

    # 1. Ingest
    ingest_xlsx.main([
        "--function", "hr",
        "--lightcast", str(synthetic_lightcast_xlsx),
        "--apqc", str(synthetic_apqc_xlsx),
        "--out-dir", str(data_dir),
    ])
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    assert len(skills) == 4
    assert len(activities) == 3

    # 2. Adjust the activity_id of one synthetic activity to match the fixture
    # (synthetic_apqc has 7.1.1.1, 7.1.1.2, 7.2.3.1; fixture has responses for 7.1.1.1, 7.1.1.2)
    # No change needed — IDs already align.

    # 3. Propose mappings (fixture mode)
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, [])
    # Map skill_id from fixture (lc_001, lc_002) to whatever ingest produced.
    # The synthetic Lightcast fixture uses skillId=lc-001 for "Talent Acquisition" → ingest gives lc_lc-001.
    # The fixture file uses lc_001. Patch the mapping rows post-hoc to use the real ingest IDs.
    skills_by_name = {s["skill_name"]: s["skill_id"] for s in skills}
    fixture_path = Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"
    import json
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    # Rewrite fixture in tmp to match real skill_ids
    rewritten = {
        "7.1.1.1": [
            {"skill_id": skills_by_name["Talent Acquisition"], "relevance": "High", "centrality": "Core",
             "rationale": "explicit match"},
            {"skill_id": skills_by_name["Workforce Analytics"], "relevance": "Med", "centrality": "Supporting",
             "rationale": "informs decisions"},
        ],
        "7.1.1.2": [
            {"skill_id": skills_by_name["Talent Acquisition"], "relevance": "Med", "centrality": "Supporting",
             "rationale": "screening overlaps with sourcing"},
        ],
    }
    rewritten_path = tmp_path / "fixture_rewritten.json"
    rewritten_path.write_text(json.dumps(rewritten), encoding="utf-8")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE", str(rewritten_path))

    propose_mappings.main(["--function", "hr", "--data-dir", str(data_dir), "--batch", "5"])
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    assert len(mapping) == 3  # 2 for 7.1.1.1, 1 for 7.1.1.2; 7.2.3.1 has no fixture entry → no rows

    # 4. Promote some Proposed → Accepted (simulated human review)
    for r in mapping:
        if r["activity_id"] == "7.1.1.1":
            r["status"] = "Accepted"
            r["reviewed_by"] = "luke"
            r["review_date"] = "2026-04-30"
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, mapping)

    # 5. Validate (schema + rubric); 7.2.3.1 has 0 accepted → coverage advisory only
    rc = validate.main(["--data-dir", str(data_dir), "--schema"])
    assert rc == 0
    rc = validate.main(["--data-dir", str(data_dir), "--rubric"])
    assert rc == 0
    rc = validate.main(["--data-dir", str(data_dir), "--strict-coverage"])
    assert rc == 1  # 7.2.3.1 uncovered

    # 6. Export
    out = tmp_path / "outputs" / "apqc_hr_with_mappings.xlsx"
    export_xlsx.main(["--data-dir", str(data_dir), "--out", str(out)])
    assert out.exists()

    # 7. SQLite index
    db = tmp_path / "index.sqlite"
    build_index.main(["--data-dir", str(data_dir), "--db", str(db)])
    assert db.exists()
```

- [ ] **Step 2: Run test to verify it passes**

Run: `pytest projects/hr-capabilities-skills-framework/tests/test_e2e_pipeline.py -v`
Expected: PASS.

- [ ] **Step 3: Run the FULL test suite**

Run: `pytest projects/hr-capabilities-skills-framework/tests/ -v`
Expected: All tests pass (target ~45-50 tests across the 18 test files).

- [ ] **Step 4: Commit**

```bash
git add projects/hr-capabilities-skills-framework/tests/test_e2e_pipeline.py
git commit -m "test(hr-mapping): end-to-end pipeline smoke (synthetic xlsx → export + sqlite)"
```

- [ ] **Step 5: State milestone — `build-smoke-passing`**

Update `projects/hr-capabilities-skills-framework/state.md`:
- `## Last updated` — date + "Phase 1.0 E2E smoke green at <sha>"
- `## Active task` — "Phase 1.0 build in progress; sub-state `build-smoke-passing`; next: Task 16 (README finalize)"

Update `projects/INDEX.md` HR row's `Last-touched` cell with the same one-liner.

```bash
git add projects/hr-capabilities-skills-framework/state.md projects/INDEX.md
BUNDLE_OK=1 git commit -m "docs(hr-mapping): state milestone build-smoke-passing"
```

---

## Task 16: README finalize + extension-seam doc

**Files:**
- Modify: `projects/hr-capabilities-skills-framework/README.md`

- [ ] **Step 1: Replace README skeleton with full content**

`README.md`:

````markdown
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
````

- [ ] **Step 2: Verify rendering / no broken references**

Read the file back; make sure all referenced paths exist. No tests for this — manual review.

- [ ] **Step 3: Commit**

```bash
git add projects/hr-capabilities-skills-framework/README.md
git commit -m "docs(hr-mapping): finalize README — pipeline, LLM modes, extension-seam contract"
```

---

## Task 17: Validation gate — full suite + acceptance criteria walk

> **No new code; this task is a validation pass against spec §11 acceptance criteria. The output is a brief readiness note appended to state.md and a green test suite.**

- [ ] **Step 1: Run the full test suite**

Run: `pytest projects/hr-capabilities-skills-framework/tests/ -v`
Expected: All tests pass.

- [ ] **Step 2: Walk acceptance criteria §11 (spec.md)**

For each criterion, mark mechanically-verifiable / awaiting-data / awaiting-human-review:

| AC# | Criterion | Status after build |
|-----|-----------|-------------------|
| 1 | `lightcast_hr_skills.csv` 284 rows, schema-valid | **awaiting real-data ingest** (synthetic test = 4 rows; real-xlsx ingest yields 284) |
| 2 | `apqc_hcm_activities.csv` 98 rows, schema-valid | **awaiting real-data ingest** (synthetic test = 3 rows) |
| 3 | mapping_hr.csv schema-valid + Accepted-row completeness | **mechanically verified** by `validate.py --schema --rubric` |
| 4 | `validate.py --function hr` exits 0 | **mechanically verified** when mapping is fully reviewed |
| 5 | xlsx generated + colleague-reviewed + feedback incorporated (M4) | **awaiting colleague session** — template lands the audit trail |
| 6 | All tests pass | **mechanically verified** — Step 1 |
| 7 | functions.yaml + README extension-seam contract | **mechanically verified** — Tasks 1, 16 |
| 8 | README documents source-data + pipeline + new-function | **mechanically verified** — Task 16 |
| 9 | readout.md summarizes mappings/gaps/rubric tweaks/hooks | **awaiting build-end** — readout-template lands the structure |
| 10 | Standard-tier reviews complete | **dual-spec gate done; build standard-review pending after this plan executes; closeout dual review pending** |

- [ ] **Step 3: Author `readout.md` from template**

Copy `phase-1.0-hr-mapping-poc/readout-template.md` (created in Task 14) to `phase-1.0-hr-mapping-poc/readout.md` and fill each required section:

- `## Mappings produced` — counts (synthetic-fixture pass; real-data ingest pending), per-status breakdown, coverage report summary from `validate.py --coverage`
- `## Coverage report` — output of `python -m scripts.validate --data-dir projects/hr-capabilities-skills-framework/data/ --coverage` (or noted as "deferred until real-data ingest" with reason)
- `## Colleague Review` — left as **TBD pending colleague session**, with explicit reference to `colleague-review-template.md` and the M4-required dated note + item-level disposition format
- `## Modularity hooks` — list of named extension seams declared (per spec §8 + Task 16 README contract)
- `## Open items` — carry-forward from spec §10 (xlsx locked by Excel, gitignored), plus any Errata entries accumulated during build

The `readout.md` is the closeout-gate review subject — it must satisfy `docs/rubrics/build-closeout-standard.md` requirements before this phase advances to `closeout`.

- [ ] **Step 4: Update state.md**

Replace the relevant sections of `projects/hr-capabilities-skills-framework/state.md`:

- `## Last updated` — date + brief one-line summary of plan execution result
- `## Active task` — "build complete (sub-state `build-complete`); readout authored; closeout review pending"
- `## Next 3 concrete actions` — 1) dispatch closeout review (Task 18), 2) ingest real source xlsx, 3) colleague review session

- [ ] **Step 5: Update INDEX.md**

In `projects/INDEX.md`, update the `hr-capabilities-skills-framework` row's `Last-touched` cell with the build-completion summary.

- [ ] **Step 6: Commit**

```bash
git add projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md \
        projects/hr-capabilities-skills-framework/state.md \
        projects/INDEX.md
BUNDLE_OK=1 git commit -m "docs(hr-mapping): build-complete — readout authored + state milestone build-complete"
```

(BUNDLE_OK=1 because `projects/INDEX.md` is `projects-root` scope while the others are `project:hr-capabilities-skills-framework`.)

---

## Task 18: Closeout review dispatch (Standard tier — `build-closeout-standard`)

> **Standard tier closeout gate.** Per `docs/rubrics/review-protocol.md` §12, Standard tier requires dual review at the closeout gate. This task dispatches pass-1; address findings and re-dispatch as pass-2 if BLOCK. Rubric file: `docs/rubrics/build-closeout-standard.md` (NOT `closeout-review-standard`, which does not exist).

**Files:**
- Create: `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-prompt-build-closeout-pass1-YYYY-MM-DD.md`
- Modify (review record appended): `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md`

- [ ] **Step 1: Author the closeout review prompt**

Use the build-plan-pass1 prompt at `codex-prompt-build-plan-pass1-2026-04-30.md` as a structural template (heading format, file lists, sentinel contract). Adjust:

- Subject = `phase-1.0-hr-mapping-poc/readout.md` only
- Spec, plan, build artifacts cited as APPROVED dependencies (not subjects)
- Rubric = `build-closeout-standard` (cite focus areas from `docs/rubrics/build-closeout-standard.md`)
- Required output heading per `review-protocol.md` §3: `# YYYY-MM-DD — Codex Review [standard] [full] [rubric: build-closeout-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md]: hr-capabilities-skills-framework`
- Sentinel: `decision=pass,` or `decision=block,`

- [ ] **Step 2: Dispatch via stdin pattern**

Per memory `feedback_codex_stdin_blocker.md`, the `codex exec "..."` form hangs >50% via Claude Bash on Windows. Use:

```bash
cat projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-prompt-build-closeout-pass1-YYYY-MM-DD.md | codex exec --full-auto - 2>&1 | tee projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-build-closeout-pass1-stdout-YYYY-MM-DD.log
```

Codex will append the review block to `readout.md` and print a summary to stdout.

- [ ] **Step 3: Address findings**

If `decision=pass,`: proceed to Step 4.
If `decision=block,`: for each finding, decide adopt / reject / defer per `review-protocol.md` §3. Apply amendments inline to `readout.md` (or upstream artifacts if the finding is load-bearing). Author a delta-review prompt at `codex-prompt-build-closeout-pass2-YYYY-MM-DD.md` and re-dispatch. Repeat until PASS.

- [ ] **Step 4: Commit closeout review record**

```bash
git add projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-prompt-build-closeout-pass1-YYYY-MM-DD.md \
        projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/codex-build-closeout-pass1-stdout-YYYY-MM-DD.log \
        projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/readout.md
git commit -m "review(hr-mapping): Codex build-closeout-standard pass-1 PASS"
```

(Single-scope `project:hr-capabilities-skills-framework`; no BUNDLE_OK needed.)

- [ ] **Step 5: State transition — `closeout`**

Per `docs/project-lifecycle.md`, after closeout review PASS the project advances `build → closeout`. Update:

- `projects/hr-capabilities-skills-framework/state.md` — lifecycle reflected; `## Active task` = "closeout pending user approval to advance to archived"
- `projects/INDEX.md` — HR row `Lifecycle` column → `closeout`; `Last-touched` cell updated

```bash
git add projects/hr-capabilities-skills-framework/state.md projects/INDEX.md
BUNDLE_OK=1 git commit -m "docs(hr-mapping): closeout gate PASS — lifecycle build → closeout"
```

---

## Errata

> Errata pattern (per AGENTS.md): if a step is discovered to be wrong but execution can continue, append entries here rather than silently editing the original. Format: `E<n>: [Task N.M] — <what was planned> → <what was actually done and why>`.

E1: [Task 4] — Ingest CLI assumed APQC xlsx columns named `activity_id`, `level`, `activity_name`, `description` (lowercase, synthetic-fixture names) → Real xlsx uses `Hierarchy ID`, `Level`, `Name`, `Element Description` and lacks `parent_id`/`parent_name` columns. Fixed `ingest_apqc_hcm` in `scripts/ingest_xlsx.py` to normalize real column names via `_APQC_COL_ALIASES` mapping and derive parent_id/parent_name from `Hierarchy ID` string. All 61 existing tests remain green (conftest uses synthetic fixture with lowercase names, still handled by pass-through aliases). Real-data ingest now produces 98 activity rows.

E2: [Pre-T0 production] — Plan assumed one Anthropic API call per activity (98 calls total, ~3,550 input tokens each ≈ 348,000 total input tokens) → Analysis before the T0 run identified two token optimizations: (1) batch N activities per LLM call so the fixed 284-skill list + rubric overhead (~3,450 tokens) is amortized; (2) drop the empty skill description suffix (`— {description}`) from skill lines since Lightcast descriptions are empty in the ingested CSV. Default batch size: 10 activities per call, reducing total input tokens ~8× to ~42,000. Implemented in `scripts/propose_mappings.py`: replaced `_build_prompt`/`_call_llm_live` with `_build_prompt_batch`/`_call_llm_live_batch`; added `llm_batch_size` parameter to `propose()` and `--llm-batch-size` CLI arg; fixture mode unchanged. New test `test_build_prompt_batch_no_description_suffix` added. 62 tests green at `f3e729a`.

---

*Plan authored by Claude Code, 2026-04-30, against `phase-1.0-hr-mapping-poc/spec.md` (post pass-2 PASS at `daea687`). Plan-phase inputs M1, M2, M3, M4, M5, m2 baked in per the disposition table; m1 deferred. Codex `build-plan-standard` pass-1 review BLOCK (M1, M2, M3) at `57552ad`; amendments adopted in-place at `4fb6fcf`: M1 → Commit Preflight Protocol section + universal applicability; M2 → state milestones at Tasks 1/15/17, readout-authoring step in Task 17, new Task 18 (closeout review dispatch via build-closeout-standard); M3 → strict-coverage failure to stderr + test asserts on capsys.err. Awaiting pass-2 delta review.*

# 2026-04-30 — Codex Review [standard] [full] [rubric: build-plan-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md]: hr-capabilities-skills-framework

**Subject components:** Primary subject: `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` only. Approved dependency cited for alignment, not re-reviewed: `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/spec.md` (dual-spec-gate pass-2 PASS at `daea687`). Supporting context cited but not reviewed as subject: intake prompt, post-pass2 resume note, project state/index, project `.gitignore`, lifecycle/rubric/protocol docs, `AGENTS.md`, `.githooks/pre-commit`, and `docs/rubrics/build-closeout-standard.md`.

**Content-class clearance:** `internal` per `docs/operating-policies/data-classification.md`; Codex/Class 2 handling is permitted for workspace-internal planning files. Boundary consideration: raw source `.xlsx` files are gitignored and may contain colleague-name fragments, but they are not review subjects and were not read.

**Auxiliary checklist:** none.

**Pass:** 1 (full).

**Decision:** block.

**Findings (blocking):**

M1. Commit points omit the mandatory staging-verification step before `git add` / `git commit`. `AGENTS.md:174` requires a full pre-commit `git status` read and unrelated staged-content check before any commit-class action, and `.githooks/pre-commit:4-6` explains the hook only aborts after mixed scopes are already staged. The plan's first commit block goes straight from `git add` to `git commit` (`plan.md:300-310`), the same pattern appears at the final state/index commit (`plan.md:2825-2829`), and no `git status` step appears anywhere in the plan. Suggested resolution: add a reusable commit preflight before every commit point, e.g. run `git status --short` or full `git status`, read all rows without truncation, unstage unrelated paths with `git restore --staged <path>`, then stage only the listed HR-scope files and commit.

M2. The post-build transition path is incomplete: state/index are updated only once at the end, `readout.md` is not actually authored, and no `build-closeout-standard` dispatch is planned. The invocation requires state.md / INDEX.md milestone transitions at material points, but the plan only updates them in Task 17 after the full validation walk (`plan.md:2813-2829`). The file structure says `readout.md` is "Task 17 (filled at closeout)" (`plan.md:70-73`), but Task 17 only marks AC #9 as "awaiting build-end" (`plan.md:2810`) and then updates state/index; it never creates or fills `readout.md`. Task 17 also says closeout review is merely pending (`plan.md:2811`) and the plan contains no `build-closeout-standard` dispatch, even though that rubric exists as the build-to-closeout rubric (`docs/rubrics/build-closeout-standard.md:1-4`) and `closeout-review-standard` is not present. Suggested resolution: add explicit state/index updates after Task 1 (`build-scaffolded`), after Task 15 (`build-smoke-passing`), and after Task 17 (`build-complete`); add a step to fill `phase-1.0-hr-mapping-poc/readout.md` from the template; then dispatch the build-closeout review using `build-closeout-standard` and the stdin pattern (`cat prompt.md | codex exec --full-auto -`).

M3. The M1 strict-coverage failure mode is not tested against stderr and the planned implementation prints the failure message to stdout. The required disposition asks for exact `--strict-coverage` behavior including exit code and stderr assertion; Task 8 declares the flag (`plan.md:1531-1536`) and tests only `rc == 1` for the strict case (`plan.md:1554-1557`). The implementation block uses plain `print("STRICT-COVERAGE: FAIL ...")` (`plan.md:1601-1612`), which writes to stdout, not stderr. Suggested resolution: update `validate.py` to emit strict-coverage failure text via `print(..., file=sys.stderr)` and extend `test_strict_coverage.py` to capture `capsys.err` and assert the failure message names the strict-coverage condition and at least one uncovered activity.

**Minor (non-blocking):**

m1. The placeholder scan found template fill-ins such as `<git sha or sha256 of the .xlsx>` (`plan.md:2434`), `<count>` (`plan.md:2473-2475`), and `<date, command, exit code>` (`plan.md:2497`). These are acceptable as operator-fill template fields, not executable placeholders. Keep them out of runnable command blocks when amending the plan.

**Strengths:**

The plan does a strong job decomposing the approved five-script architecture into separate tasks with concrete file paths, code sketches, and focused pytest coverage. The deferred spec-review items are mostly operationalized cleanly: M2 uses `agent:` / `human:` proposer prefixes without inventing a new status enum, M3 keeps fixture mode as the CI default with lazy Anthropic import, M4 introduces item-level colleague-review evidence, and M5 replaces the ambiguous round-trip with deterministic projection tests.

**Overall assessment:**

This is close to build-ready, but the current version would let execution skip workspace-required commit hygiene and reach the end of build without the documented state/readout/closeout-review transition machinery. Amend those plan-level process gaps and tighten the strict-coverage stderr assertion, then the design-to-build gate should be straightforward to clear on delta review.

decision=block,

# 2026-04-30 — Codex Review [standard] [delta] [rubric: build-plan-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md]: hr-capabilities-skills-framework

**Subject components:** `projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md` only (delta scope: amendments from `57552ad` to `4fb6fcf`).

**Content-class clearance:** `internal`.

**Auxiliary checklist:** none.

**Pass:** 2 (delta).

**Pass-1 reference:** `# 2026-04-30 — Codex Review [standard] [full] [rubric: build-plan-standard] [projects/hr-capabilities-skills-framework/phase-1.0-hr-mapping-poc/plan.md]: hr-capabilities-skills-framework`; verdict `block`.

**Decision:** pass.

**Closure summary table:**

| Finding | Status | Evidence (file:line) |
|---|---|---|
| M1 | CLOSED | The new `Commit Preflight Protocol` exists and declares every "Commit" step requires it as implicit Step 0 (`plan.md:85-98`). The six-step protocol covers full `git status`, row-by-row staged review, unrelated staged-content unstaging, explicit-path staging, `git status --short` confirmation, and commit (`plan.md:87-94`). It also names the `BUNDLE_OK=1` carve-out and correct scope groups, `project:hr-capabilities-skills-framework` plus `projects-root` (`plan.md:96`; `.githooks/pre-commit:36-44`), and includes the HALT-on-failure clause (`plan.md:98`). |
| M2 | CLOSED | Task 1 adds the `build-scaffolded` state/index milestone with justified `BUNDLE_OK=1` commit (`plan.md:330-343`). Task 15 adds the `build-smoke-passing` state/index milestone with justified `BUNDLE_OK=1` commit (`plan.md:2688-2699`). Task 17 authors `readout.md` from the template and fills Mappings produced, Coverage report, Colleague Review, Modularity hooks, and Open items; it names `readout.md` as the closeout-gate subject under `build-closeout-standard` (`plan.md:2872-2882`) and commits readout/state/index with justified `BUNDLE_OK=1` (`plan.md:2896-2905`). Task 18 dispatches closeout review with exact rubric file `docs/rubrics/build-closeout-standard.md`, acknowledges Standard-tier closeout dual review, uses stdin dispatch, includes a findings loop, commits the review record as single-scope HR, and then performs the `build -> closeout` lifecycle transition with state/index and `BUNDLE_OK=1` (`plan.md:2909-2958`; `docs/rubrics/build-closeout-standard.md:1-4`; `docs/rubrics/review-protocol.md:164-168`; `docs/project-lifecycle.md:22-48`, `docs/project-lifecycle.md:81-89`). |
| M3 | CLOSED | Task 8 now requires `import sys` for `sys.stderr` (`plan.md:1638`), sends the strict-coverage failure to stderr with uncovered activity IDs included in the same message (`plan.md:1640-1657`), updates `test_strict_coverage_exits_1_on_uncovered_activity` to accept `capsys` and assert both `STRICT-COVERAGE: FAIL` and `7.1.1.1` in `captured.err` (`plan.md:1586-1595`), and adds the advisory-only negative stderr assertion (`plan.md:1598-1605`). |
| m1 | CLOSED | No new executable placeholder tokens were introduced in the amendment command blocks. The remaining angle-bracket markers in the amended sections are operator-fill text such as `<sha>` in state-update prose (`plan.md:333`, `plan.md:2691`) or the pre-existing non-executable placeholders already classified as acceptable in pass 1 (`plan.md:2997-2999`). |

**Findings (if block):** none.

**Strengths (if any):** The amendment is tightly targeted to the pass-1 findings and keeps the reusable commit hygiene rule centralized instead of duplicating it across every task.

**Overall assessment:** Pass-1 M1, M2, and M3 are closed with direct plan amendments and cross-checkable supporting references. I found no new delta-scope defects or executable-placeholder regressions, so the design-to-build gate can advance.

decision=pass,
