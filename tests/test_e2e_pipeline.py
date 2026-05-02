"""End-to-end smoke: synthetic xlsx → ingest → propose → validate → export."""
from __future__ import annotations

from pathlib import Path

from scripts import common, ingest_xlsx, propose_mappings, validate, export_xlsx, build_index


def test_pipeline_smoke(
    tmp_path: Path, monkeypatch,
    synthetic_lightcast_xlsx: Path, synthetic_apqc_xlsx: Path,
):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "fixture")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "rubric.md").write_text("# Rubric\nplaceholder\n", encoding="utf-8")

    # 1. Ingest
    ingest_xlsx.main([
        "--function", "hr",
        "--lightcast", str(synthetic_lightcast_xlsx),
        "--apqc", str(synthetic_apqc_xlsx),
        "--out-dir", str(data_dir),
    ])
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    assert len(skills) == 4
    assert len(activities) == 3

    # 2. Adjust the activity_id of one synthetic activity to match the fixture
    # (synthetic_apqc has 7.1.1.1, 7.1.1.2, 7.2.3.1; fixture has responses for 7.1.1.1, 7.1.1.2)
    # No change needed — IDs already align.

    # 3. Propose mappings (fixture mode)
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, [])
    # Map skill_id from fixture (lc_001, lc_002) to whatever ingest produced.
    # The synthetic Lightcast fixture uses skillId=lc-001 for "Talent Acquisition" → ingest gives lc_lc-001.
    # The fixture file uses lc_001. Patch the mapping rows post-hoc to use the real ingest IDs.
    skills_by_name = {s["skill_name"]: s["skill_id"] for s in skills}
    fixture_path = Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"
    import json
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    # Rewrite fixture in tmp to match real skill_ids
    rewritten = {
        "7.1.1.1": [
            {"skill_id": skills_by_name["Talent Acquisition"], "relevance": "High", "centrality": "Core",
             "rationale": "explicit match"},
            {"skill_id": skills_by_name["Workforce Analytics"], "relevance": "Med", "centrality": "Supporting",
             "rationale": "informs decisions"},
        ],
        "7.1.1.2": [
            {"skill_id": skills_by_name["Talent Acquisition"], "relevance": "Med", "centrality": "Supporting",
             "rationale": "screening overlaps with sourcing"},
        ],
    }
    rewritten_path = tmp_path / "fixture_rewritten.json"
    rewritten_path.write_text(json.dumps(rewritten), encoding="utf-8")
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE", str(rewritten_path))

    propose_mappings.main(["--function", "hr", "--data-dir", str(data_dir), "--batch", "5"])
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    assert len(mapping) == 3  # 2 for 7.1.1.1, 1 for 7.1.1.2; 7.2.3.1 has no fixture entry → no rows

    # 4. Promote some Proposed → Accepted (simulated human review)
    for r in mapping:
        if r["activity_id"] == "7.1.1.1":
            r["status"] = "Accepted"
            r["reviewed_by"] = "luke"
            r["review_date"] = "2026-04-30"
    common.write_csv(data_dir / "mapping_hr.csv", common.MAPPING_COLUMNS, mapping)

    # 5. Validate (schema + rubric); 7.2.3.1 has 0 accepted → coverage advisory only
    rc = validate.main(["--data-dir", str(data_dir), "--schema"])
    assert rc == 0
    rc = validate.main(["--data-dir", str(data_dir), "--rubric"])
    assert rc == 0
    rc = validate.main(["--data-dir", str(data_dir), "--strict-coverage"])
    assert rc == 1  # 7.2.3.1 uncovered

    # 6. Export
    out = tmp_path / "outputs" / "apqc_hr_with_mappings.xlsx"
    export_xlsx.main(["--data-dir", str(data_dir), "--out", str(out)])
    assert out.exists()

    # 7. SQLite index
    db = tmp_path / "index.sqlite"
    build_index.main(["--data-dir", str(data_dir), "--db", str(db)])
    assert db.exists()
