"""Propose candidate skill mappings for each APQC HCM activity.

LLM mode boundary (M3 bake-in):
  HR_MAPPING_LLM_MODE=fixture  (default) reads canned responses from HR_MAPPING_LLM_FIXTURE
  HR_MAPPING_LLM_MODE=live      calls the live Anthropic API (see Task 7)
  HR_MAPPING_LLM_BATCH_SIZE=N (live only, default 10): activities per LLM call

Idempotency (spec §4.2):
  Only emits rows for (activity_id, skill_id) pairs not already present in mapping_hr.csv.
  Never modifies existing rows regardless of status.

Named extension seam (per spec §8): rubric-prompt assembly lives in `_build_prompt_batch`;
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
DEFAULT_LLM_BATCH_SIZE = 10
MAX_CANDIDATES_PER_ACTIVITY = 5


def _build_prompt_batch(activities: list[dict], skills: list[dict], rubric_text: str) -> str:
    """Compose the rubric-anchored prompt for a batch of activities."""
    skill_lines = "\n".join(
        f"- {s['skill_id']}: {s['skill_name']}"
        for s in skills
    )
    activity_lines = "\n".join(
        f"  {a['activity_id']}: {a['activity_name']}"
        for a in activities
    )
    activity_ids = json.dumps([a['activity_id'] for a in activities])
    return (
        f"You are mapping APQC HCM Level-4 activities to Lightcast HR skills using this rubric:\n\n"
        f"{rubric_text}\n\n"
        f"ACTIVITIES:\n{activity_lines}\n\n"
        f"CANDIDATE SKILLS (full Lightcast HR list):\n{skill_lines}\n\n"
        f"Return a JSON object with one key per activity_id: {activity_ids}\n"
        f"Each value is an array of up to {MAX_CANDIDATES_PER_ACTIVITY} mappings:\n"
        f'  {{"skill_id": "...", "relevance": "High|Med|Low",\n'
        f'    "centrality": "Core|Supporting", "rationale": "1-3 sentences"}}\n'
        f"Rationale is REQUIRED for every mapping and must justify both scores."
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


def _call_llm_live_batch(
    activities: list[dict], skills: list[dict], rubric_text: str
) -> dict[str, list[dict]]:
    """Call Anthropic API with a batch of activities; returns dict keyed by activity_id."""
    client = _anthropic_client()
    prompt = _build_prompt_batch(activities, skills, rubric_text)
    response = client.messages.create(
        model=AGENT_ID,
        max_tokens=max(2000, 700 * len(activities)),
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    result = json.loads(text)
    if not isinstance(result, dict):
        raise ValueError(f"Batch LLM response must be a JSON object, got {type(result).__name__}")
    return result


def propose(
    data_dir: Path,
    batch: int = DEFAULT_BATCH,
    llm_batch_size: int = DEFAULT_LLM_BATCH_SIZE,
) -> int:
    """Main proposal loop. Returns number of new rows added."""
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping_path = data_dir / "mapping_hr.csv"
    if mapping_path.exists():
        existing = common.read_csv(mapping_path)
    else:
        existing = []

    existing_pairs = {(r["activity_id"], r["skill_id"]) for r in existing}
    rubric_text = (
        (data_dir / "rubric.md").read_text(encoding="utf-8")
        if (data_dir / "rubric.md").exists()
        else ""
    )

    mode = os.environ.get("HR_MAPPING_LLM_MODE", "fixture")
    today = date.today().isoformat()
    new_rows: list[dict] = []

    # Build list of activities to process (not already covered, limited to batch)
    to_process: list[dict] = []
    for activity in activities:
        if len(to_process) >= batch:
            break
        if any(p[0] == activity["activity_id"] for p in existing_pairs):
            continue
        to_process.append(activity)

    if mode == "fixture":
        # Per-activity fixture lookups (unchanged behavior; tests depend on this path)
        for activity in to_process:
            candidates = _call_llm_fixture(activity["activity_id"])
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

    elif mode == "live":
        # Chunked batching: amortises fixed skills+rubric overhead across N activities per call
        chunk_size = max(1, llm_batch_size)
        for i in range(0, len(to_process), chunk_size):
            chunk = to_process[i : i + chunk_size]
            batch_result = _call_llm_live_batch(chunk, skills, rubric_text)
            for activity in chunk:
                candidates = batch_result.get(activity["activity_id"], [])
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

    else:
        raise ValueError(f"Unknown HR_MAPPING_LLM_MODE: {mode}")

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
    parser.add_argument("--llm-batch-size", type=int, default=DEFAULT_LLM_BATCH_SIZE,
                        help="Activities per LLM call in live mode (cost control)")
    args = parser.parse_args(argv)
    n = propose(args.data_dir, batch=args.batch, llm_batch_size=args.llm_batch_size)
    print(f"Added {n} Proposed rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
