"""Readout template has the required structure for objective verification of AC #5."""
from __future__ import annotations

from pathlib import Path

PHASE_DIR = Path(__file__).resolve().parents[1] / "phase-1.0-hr-mapping-poc"


def test_colleague_review_template_exists():
    assert (PHASE_DIR / "colleague-review-template.md").is_file()


def test_readout_template_exists():
    assert (PHASE_DIR / "readout-template.md").is_file()


def test_readout_template_has_required_sections():
    text = (PHASE_DIR / "readout-template.md").read_text(encoding="utf-8")
    required = [
        "## Mappings produced",
        "## Coverage report",
        "## Colleague Review",
        "## Modularity hooks",
        "## Open items",
    ]
    for heading in required:
        assert heading in text, f"readout-template missing required section: {heading}"


def test_colleague_review_template_has_dispositions_table():
    text = (PHASE_DIR / "colleague-review-template.md").read_text(encoding="utf-8")
    # Item-level disposition table required (M4)
    assert "| activity_id |" in text or "| Activity ID |" in text
    assert "disposition" in text.lower()
    assert "## Attendees" in text or "## Reviewers" in text
