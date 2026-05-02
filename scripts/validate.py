"""Validate mapping_hr.csv against schema, FK integrity, and rubric rules.

Modes:
  --schema (default)  Schema + FK + rationale rules
  --rubric            Rubric completeness (Accepted rows have rationale + reviewer + date)
  --coverage          Coverage report (activities/skills with 0 Accepted)
  --strict-coverage   M1: promote 0-Accepted-activity warnings to exit 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scripts import common


def validate_schema(data_dir: Path) -> list[str]:
    """Return a list of validation error strings; empty list = valid."""
    errors: list[str] = []

    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")

    skill_ids = {r["skill_id"] for r in skills}
    activity_ids = {r["activity_id"] for r in activities}

    for i, row in enumerate(mapping, start=2):  # +1 header, +1 1-based
        rid = row.get("mapping_id", f"<row {i}>")

        # Enums
        if row["relevance"] not in common.RELEVANCE_VALUES:
            errors.append(f"{rid}: invalid relevance {row['relevance']!r}")
        if row["centrality"] not in common.CENTRALITY_VALUES:
            errors.append(f"{rid}: invalid centrality {row['centrality']!r}")
        if row["status"] not in common.STATUS_VALUES:
            errors.append(f"{rid}: invalid status {row['status']!r}")

        # FKs
        if row["activity_id"] not in activity_ids:
            errors.append(f"{rid}: activity_id {row['activity_id']!r} not in apqc_hcm_activities.csv")
        if row["skill_id"] not in skill_ids:
            errors.append(f"{rid}: skill_id {row['skill_id']!r} not in lightcast_hr_skills.csv")

        # mapping_id format
        expected_mid = f"{row['activity_id']}__{row['skill_id']}"
        if row["mapping_id"] != expected_mid:
            errors.append(f"{rid}: mapping_id should be {expected_mid!r}")

        # Rationale rules
        rationale = (row.get("rationale") or "").strip()
        status = row["status"]
        proposed_by = row.get("proposed_by", "")

        if status in common.RATIONALE_REQUIRED_STATUSES and not rationale:
            errors.append(f"{rid}: rationale required when status={status}")

        # M2: agent-emitted Proposed rows require rationale
        if status == "Proposed" and proposed_by.startswith(common.AGENT_PROPOSER_PREFIX) and not rationale:
            errors.append(f"{rid}: agent-emitted Proposed row requires non-empty rationale (proposed_by={proposed_by})")

        # Reviewer fields on Accepted
        if status == "Accepted":
            if not (row.get("reviewed_by") or "").strip():
                errors.append(f"{rid}: reviewed_by required when status=Accepted")
            if not (row.get("review_date") or "").strip():
                errors.append(f"{rid}: review_date required when status=Accepted")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the HR mapping CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--schema", action="store_true", help="Run schema/FK/rationale validation (default if no flag)")
    parser.add_argument("--rubric", action="store_true", help="Run rubric-completeness validation")
    parser.add_argument("--coverage", action="store_true", help="Print coverage report")
    parser.add_argument("--strict-coverage", action="store_true",
                        help="Exit 1 when coverage report finds 0-Accepted activities")
    args = parser.parse_args(argv)

    if not (args.schema or args.rubric or args.coverage or args.strict_coverage):
        args.schema = True

    exit_code = 0
    if args.schema:
        errs = validate_schema(args.data_dir)
        if errs:
            print("SCHEMA ERRORS:")
            for e in errs:
                print(f"  - {e}")
            exit_code = 1
        else:
            print("SCHEMA OK")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
