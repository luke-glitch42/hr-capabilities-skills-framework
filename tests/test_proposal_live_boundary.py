"""Live-mode boundary: env-var-gated; Anthropic SDK called when set; default is fixture."""
from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from scripts import common, propose_mappings


def _setup(tmp_path: Path) -> None:
    common.write_csv(tmp_path / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, [
        {"skill_id": "lc_001", "skill_name": "Talent Acquisition", "category": "Human Resources",
         "subcategory": "", "description": "Sourcing.", "lightcast_url": ""},
    ])
    common.write_csv(tmp_path / "apqc_hcm_activities.csv", common.APQC_COLUMNS, [
        {"activity_id": "7.1.1.1", "activity_name": "Recruit candidates", "level": 4,
         "parent_process_id": "7.1.1", "parent_process_name": "Acquire", "description": ""},
    ])
    common.write_csv(tmp_path / "mapping_hr.csv", common.MAPPING_COLUMNS, [])


def test_default_mode_is_fixture(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("HR_MAPPING_LLM_MODE", raising=False)
    monkeypatch.setenv("HR_MAPPING_LLM_FIXTURE",
                       str(Path(__file__).parent / "fixtures" / "llm_responses" / "sample.json"))
    _setup(tmp_path)
    n = propose_mappings.propose(tmp_path, batch=5)
    assert n >= 1


def test_live_mode_calls_anthropic_sdk(monkeypatch, tmp_path: Path):
    """When HR_MAPPING_LLM_MODE=live, the Anthropic client is invoked once per LLM batch."""
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "live")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    fake_response = MagicMock()
    fake_response.content = [MagicMock(text=json.dumps({
        "7.1.1.1": [{"skill_id": "lc_001", "relevance": "High", "centrality": "Core",
                     "rationale": "live-mode rationale"}]
    }))]
    fake_messages = MagicMock()
    fake_messages.create.return_value = fake_response
    fake_client = MagicMock()
    fake_client.messages = fake_messages

    monkeypatch.setattr(propose_mappings, "_anthropic_client", lambda: fake_client)

    _setup(tmp_path)
    n = propose_mappings.propose(tmp_path, batch=1)
    assert n == 1
    assert fake_messages.create.called

    rows = common.read_csv(tmp_path / "mapping_hr.csv")
    assert rows[0]["rationale"] == "live-mode rationale"


def test_live_mode_without_api_key_raises(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("HR_MAPPING_LLM_MODE", "live")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    _setup(tmp_path)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        propose_mappings.propose(tmp_path, batch=1)


def test_build_prompt_batch_no_description_suffix():
    skills = [{"skill_id": "lc_001", "skill_name": "Talent Acquisition", "description": "some desc"}]
    activities = [{"activity_id": "7.1.1.1", "activity_name": "Recruit candidates"}]
    prompt = propose_mappings._build_prompt_batch(activities, skills, rubric_text="")
    assert "— some desc" not in prompt
    assert "lc_001: Talent Acquisition" in prompt
