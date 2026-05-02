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
