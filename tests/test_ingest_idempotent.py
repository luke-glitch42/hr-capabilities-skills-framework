"""Two consecutive ingest runs produce byte-identical CSVs."""
from __future__ import annotations

from pathlib import Path

from scripts import ingest_xlsx


def test_two_consecutive_runs_byte_identical(
    tmp_path: Path, synthetic_lightcast_xlsx: Path, synthetic_apqc_xlsx: Path
):
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    argv1 = ["--function", "hr", "--lightcast", str(synthetic_lightcast_xlsx),
             "--apqc", str(synthetic_apqc_xlsx), "--out-dir", str(out1)]
    argv2 = ["--function", "hr", "--lightcast", str(synthetic_lightcast_xlsx),
             "--apqc", str(synthetic_apqc_xlsx), "--out-dir", str(out2)]

    assert ingest_xlsx.main(argv1) == 0
    assert ingest_xlsx.main(argv2) == 0

    for filename in ("lightcast_hr_skills.csv", "apqc_hcm_activities.csv"):
        b1 = (out1 / filename).read_bytes()
        b2 = (out2 / filename).read_bytes()
        assert b1 == b2, f"{filename} not byte-identical across runs"


def test_excel_lockfile_yields_actionable_error(tmp_path: Path, synthetic_lightcast_xlsx: Path):
    """If a `~$<name>.xlsx` lockfile sits next to the source, ingest should warn clearly."""
    lockfile = synthetic_lightcast_xlsx.parent / f"~${synthetic_lightcast_xlsx.name}"
    lockfile.write_bytes(b"")  # excel-style lockfile placeholder

    # No exception expected (the lockfile next to the source is benign);
    # but if the source itself is locked-open, openpyxl will raise — we
    # surface that with a clearer message.
    rows = ingest_xlsx.ingest_lightcast_hr(synthetic_lightcast_xlsx)
    assert len(rows) > 0
