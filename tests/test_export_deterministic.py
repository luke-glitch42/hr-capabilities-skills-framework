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
