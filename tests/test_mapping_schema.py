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
