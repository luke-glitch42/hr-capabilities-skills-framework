"""Verify functions.yaml parses and `hr` entry resolves all expected fields."""
from __future__ import annotations

from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_functions_yaml_exists():
    assert (PROJECT_ROOT / "data" / "functions.yaml").is_file()


def test_hr_entry_resolves_all_fields():
    cfg = yaml.safe_load((PROJECT_ROOT / "data" / "functions.yaml").read_text(encoding="utf-8"))
    hr = cfg["functions"]["hr"]
    assert hr["display_name"] == "Human Resources"
    assert hr["lightcast_filter"]["column"] == "categoryName"
    assert hr["lightcast_filter"]["value"] == "Human Resources"
    assert hr["apqc_filter"]["tab"] == "7.0"
    assert hr["apqc_filter"]["level_value"] == 4
    assert hr["mapping_csv"] == "data/mapping_hr.csv"
    assert hr["rubric_path"] == "data/rubric.md"
