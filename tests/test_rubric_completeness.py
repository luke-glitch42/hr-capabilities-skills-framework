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
