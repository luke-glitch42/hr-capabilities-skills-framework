"""Verify schema constants match spec §5."""
from __future__ import annotations

from scripts import common


def test_lightcast_columns():
    assert common.LIGHTCAST_COLUMNS == [
        "skill_id", "skill_name", "category", "subcategory", "description", "lightcast_url",
    ]


def test_apqc_columns():
    assert common.APQC_COLUMNS == [
        "activity_id", "activity_name", "level", "parent_process_id", "parent_process_name", "description",
    ]


def test_mapping_columns():
    assert common.MAPPING_COLUMNS == [
        "mapping_id", "activity_id", "skill_id",
        "relevance", "centrality", "status", "rationale",
        "proposed_by", "proposed_date", "reviewed_by", "review_date",
    ]


def test_enums():
    assert common.RELEVANCE_VALUES == {"High", "Med", "Low"}
    assert common.CENTRALITY_VALUES == {"Core", "Supporting"}
    assert common.STATUS_VALUES == {"Proposed", "Accepted", "Rejected", "NeedsReview"}


def test_rationale_required_statuses():
    assert common.RATIONALE_REQUIRED_STATUSES == {"Accepted", "Rejected", "NeedsReview"}


def test_skill_id_strategy_with_lightcast_id():
    assert common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id="lc-001") == "lc_lc-001"


def test_skill_id_strategy_fallback_hash():
    sid = common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id=None)
    assert sid.startswith("lc_")
    assert len(sid) == 3 + 12  # "lc_" + 12 hex
    assert all(c in "0123456789abcdef" for c in sid[3:])


def test_skill_id_normalization_consistent():
    a = common.derive_skill_id("Talent Acquisition", "Human Resources", lightcast_id=None)
    b = common.derive_skill_id("  talent  acquisition  ", "Human Resources", lightcast_id=None)
    assert a == b


def test_skill_id_no_double_underscore():
    sid = common.derive_skill_id("Foo Bar", "HR", lightcast_id=None)
    assert "__" not in sid


def test_mapping_id_format():
    assert common.derive_mapping_id("7.1.1.1", "lc_001") == "7.1.1.1__lc_001"


def test_mapping_id_rejects_double_underscore_in_components():
    import pytest

    with pytest.raises(ValueError, match="__"):
        common.derive_mapping_id("7.1__1.1", "lc_001")
    with pytest.raises(ValueError, match="__"):
        common.derive_mapping_id("7.1.1.1", "lc__001")
