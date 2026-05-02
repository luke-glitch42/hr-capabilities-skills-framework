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
