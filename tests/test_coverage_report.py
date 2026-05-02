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
