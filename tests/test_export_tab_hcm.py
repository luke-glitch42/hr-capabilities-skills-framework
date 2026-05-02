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
