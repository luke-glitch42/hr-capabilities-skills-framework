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
