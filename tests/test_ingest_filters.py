"""Filter-logic tests using synthetic xlsx fixtures."""
from __future__ import annotations

from pathlib import Path

from scripts import ingest_xlsx


def test_lightcast_hr_filter_yields_synth_rows(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    assert len(rows) == 4  # 4 HR rows in the synthetic fixture
    assert all(r["category"] == "Human Resources" for r in rows)
    skill_names = {r["skill_name"] for r in rows}
    assert skill_names == {
        "Talent Acquisition", "Workforce Analytics",
        "Compensation Design", "Performance Management",
    }


def test_lightcast_skill_id_uses_internal_when_present(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    by_name = {r["skill_name"]: r for r in rows}
    assert by_name["Talent Acquisition"]["skill_id"] == "lc_lc-001"


def test_lightcast_skill_id_falls_back_to_hash_when_missing(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    by_name = {r["skill_name"]: r for r in rows}
    sid = by_name["Compensation Design"]["skill_id"]
    assert sid.startswith("lc_")
    assert len(sid) == 3 + 12


def test_lightcast_skill_id_uniqueness_enforced(synthetic_lightcast_xlsx: Path):
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    ids = [r["skill_id"] for r in rows]
    assert len(ids) == len(set(ids))


def test_apqc_hcm_l4_filter_yields_synth_rows(synthetic_apqc_xlsx: Path):
    rows = ingest_xlsx.ingest_apqc_hcm(synthetic_apqc_xlsx)
    assert len(rows) == 3  # 3 L4 rows in the synthetic fixture
    assert all(r["level"] == 4 for r in rows)
    activity_ids = {r["activity_id"] for r in rows}
    assert activity_ids == {"7.1.1.1", "7.1.1.2", "7.2.3.1"}


def test_apqc_activity_id_preserved_as_string(synthetic_apqc_xlsx: Path):
    rows = ingest_xlsx.ingest_apqc_hcm(synthetic_apqc_xlsx)
    # IDs must remain as dotted strings, not get coerced to floats
    for r in rows:
        assert isinstance(r["activity_id"], str)
        assert "." in r["activity_id"]
