"""Propose candidate skill mappings for each APQC HCM activity.

LLM mode boundary (M3 bake-in):
  HR_MAPPING_LLM_MODE=fixture  (default) reads canned responses from HR_MAPPING_LLM_FIXTURE
  HR_MAPPING_LLM_MODE=live      calls the live Anthropic API (see Task 7)

Idempotency (spec §4.2):
  Only emits rows for (activity_id, skill_id) pairs not already present in mapping_hr.csv.
  Never modifies existing rows regardless of status.

Named extension seam (per spec §8): rubric-prompt assembly lives in `_build_prompt`;
new functions override prompt construction by adding a sibling function and dispatching on --function.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from scripts import common


AGENT_ID = os.environ.get("HR_MAPPING_AGENT_ID", "claude-opus-4-7")
DEFAULT_BATCH = 10
MAX_CANDIDATES_PER_ACTIVITY = 5


def _build_prompt(activity: dict, skills: list[dict], rubric_text: str) -> str:
    """Compose the rubric-anchored prompt for one activity."""
    skill_lines = "\n".join(
        f"- {s['skill_id']}: {s['skill_name']} — {s.get('description', '')}".strip()
        for s in skills
    )
    return (
        f"You are mapping APQC HCM Level-4 activities to Lightcast HR skills using this rubric:\n\n"
        f"{rubric_text}\n\n"
        f"ACTIVITY:\n"
        f"  id: {activity['activity_id']}\n"
        f"  name: {activity['activity_name']}\n"
        f"  description: {activity.get('description', '')}\n\n"
        f"CANDIDATE SKILLS (full Lightcast HR list):\n{skill_lines}\n\n"
        f"Return up to {MAX_CANDIDATES_PER_ACTIVITY} mappings as a JSON array. Each item:\n"
        f'  {{"skill_id": "...", "relevance": "High|Med|Low",\n'
        f'    "centrality": "Core|Supporting", "rationale": "1-3 sentences"}}\n'
        f"Rationale is REQUIRED and must justify both scores."
    )


def _call_llm_fixture(activity_id: str) -> list[dict]:
    fixture_path = os.environ.get("HR_MAPPING_LLM_FIXTURE")
    if not fixture_path:
        raise RuntimeError("HR_MAPPING_LLM_MODE=fixture but HR_MAPPING_LLM_FIXTURE not set")
    data = json.loads(Path(fixture_path).read_text(encoding="utf-8"))
    return list(data.get(activity_id, []))


def _anthropic_client():
    """Lazy import; raises if API key missing."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("HR_MAPPING_LLM_MODE=live requires ANTHROPIC_API_KEY")
    import anthropic  # type: ignore
    return anthropic.Anthropic()


def _call_llm_live(activity: dict, skills: list[dict], rubric_text: str) -> list[dict]:
    """Call Anthropic API and parse a JSON-array response."""
    client = _anthropic_client()
    prompt = _build_prompt(activity, skills, rubric_text)
    response = client.messages.create(
        model=AGENT_ID,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text
    # Strip optional code fence
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(text)


def propose(data_dir: Path, batch: int = DEFAULT_BATCH) -> int:
    """Main proposal loop. Returns number of new rows added."""
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping_path = data_dir / "mapping_hr.csv"
    if mapping_path.exists():
        existing = common.read_csv(mapping_path)
    else:
        existing = []

    existing_pairs = {(r["activity_id"], r["skill_id"]) for r in existing}
    rubric_text = (data_dir / "rubric.md").read_text(encoding="utf-8") if (data_dir / "rubric.md").exists() else ""

    mode = os.environ.get("HR_MAPPING_LLM_MODE", "fixture")
    today = date.today().isoformat()
    new_rows: list[dict] = []
    processed = 0

    for activity in activities:
        if processed >= batch:
            break
        # Skip activities already fully covered (any existing row counts)
        if any(p[0] == activity["activity_id"] for p in existing_pairs):
            continue
        processed += 1

        if mode == "fixture":
            candidates = _call_llm_fixture(activity["activity_id"])
        elif mode == "live":
            candidates = _call_llm_live(activity, skills, rubric_text)
        else:
            raise ValueError(f"Unknown HR_MAPPING_LLM_MODE: {mode}")

        for cand in candidates[:MAX_CANDIDATES_PER_ACTIVITY]:
            pair = (activity["activity_id"], cand["skill_id"])
            if pair in existing_pairs:
                continue
            rationale = (cand.get("rationale") or "").strip()
            if not rationale:
                raise ValueError(
                    f"Agent returned empty rationale for {activity['activity_id']}/{cand['skill_id']} "
                    f"— refusing to emit (M2 invariant)"
                )
            new_rows.append({
                "mapping_id": common.derive_mapping_id(activity["activity_id"], cand["skill_id"]),
                "activity_id": activity["activity_id"],
                "skill_id": cand["skill_id"],
                "relevance": cand["relevance"],
                "centrality": cand["centrality"],
                "status": "Proposed",
                "rationale": rationale,
                "proposed_by": f"{common.AGENT_PROPOSER_PREFIX}{AGENT_ID}",
                "proposed_date": today,
                "reviewed_by": "",
                "review_date": "",
            })
            existing_pairs.add(pair)

    if new_rows:
        all_rows = existing + new_rows
        common.write_csv(mapping_path, common.MAPPING_COLUMNS, all_rows)

    return len(new_rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Propose mappings for uncovered activities.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--batch", type=int, default=DEFAULT_BATCH,
                        help="Max activities to process this run (cost control)")
    args = parser.parse_args(argv)
    n = propose(args.data_dir, batch=args.batch)
    print(f"Added {n} Proposed rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
