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
