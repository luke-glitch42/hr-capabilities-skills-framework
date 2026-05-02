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
