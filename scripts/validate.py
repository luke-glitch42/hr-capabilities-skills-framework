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


def validate_rubric_completeness(data_dir: Path) -> list[str]:
    errors: list[str] = []
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    for r in mapping:
        if r["status"] != "Accepted":
            continue
        rid = r["mapping_id"]
        if not (r.get("rationale") or "").strip():
            errors.append(f"{rid}: Accepted row missing rationale")
        if not (r.get("reviewed_by") or "").strip():
            errors.append(f"{rid}: Accepted row missing reviewed_by")
        if not (r.get("review_date") or "").strip():
            errors.append(f"{rid}: Accepted row missing review_date")
    return errors


def coverage_report(data_dir: Path) -> dict:
    """Return {activities_with_zero_accepted: [...], skills_with_zero_accepted: [...]}."""
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")

    accepted = [r for r in mapping if r["status"] == "Accepted"]
    activities_with_accepted = {r["activity_id"] for r in accepted}
    skills_with_accepted = {r["skill_id"] for r in accepted}

    return {
        "activities_with_zero_accepted": sorted(
            r["activity_id"] for r in activities if r["activity_id"] not in activities_with_accepted
        ),
        "skills_with_zero_accepted": sorted(
            r["skill_id"] for r in skills if r["skill_id"] not in skills_with_accepted
        ),
    }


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

    if args.coverage or args.strict_coverage:
        rep = coverage_report(args.data_dir)
        print("COVERAGE REPORT:")
        print(f"  Activities with 0 Accepted: {len(rep['activities_with_zero_accepted'])}")
        for aid in rep["activities_with_zero_accepted"]:
            print(f"    - {aid}")
        print(f"  Skills with 0 Accepted: {len(rep['skills_with_zero_accepted'])}")
        for sid in rep["skills_with_zero_accepted"]:
            print(f"    - {sid}")
        if args.strict_coverage and rep["activities_with_zero_accepted"]:
            uncovered = ", ".join(rep["activities_with_zero_accepted"])
            print(
                f"STRICT-COVERAGE: FAIL — activities with 0 Accepted mappings: {uncovered}",
                file=sys.stderr,
            )
            exit_code = 1

    if args.rubric:
        errs = validate_rubric_completeness(args.data_dir)
        if errs:
            print("RUBRIC ERRORS:")
            for e in errs:
                print(f"  - {e}")
            exit_code = 1
        else:
            print("RUBRIC OK")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
