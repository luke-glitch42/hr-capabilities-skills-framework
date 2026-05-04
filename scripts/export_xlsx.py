"""Export the colleague-facing .xlsx workbook from the canonical CSVs."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import Workbook

from scripts import common


MAX_SKILLS = 5

HCM_HEADERS = [
    "activity_id", "activity_name", "level",
    "parent_process_id", "parent_process_name",
    *[f"Lightcast Skill {i}" for i in range(1, MAX_SKILLS + 1)],
    "Mapping count",
    "Core skill names",
    "description",
]


def _build_hcm_tab(wb: Workbook, activities: list[dict], skills_by_id: dict, accepted: list[dict]) -> None:
    ws = wb.create_sheet("HCM Activities")
    ws.append(HCM_HEADERS)

    accepted_by_activity: dict[str, list[dict]] = {}
    for r in accepted:
        accepted_by_activity.setdefault(r["activity_id"], []).append(r)

    for a in activities:
        rows = accepted_by_activity.get(a["activity_id"], [])
        # Sort skills by skill_name for deterministic output
        rows = sorted(rows, key=lambda r: skills_by_id[r["skill_id"]]["skill_name"])
        skill_names = [skills_by_id[r["skill_id"]]["skill_name"] for r in rows]
        core_names = [skills_by_id[r["skill_id"]]["skill_name"] for r in rows if r["centrality"] == "Core"]
        skill_cols = (skill_names + [""] * MAX_SKILLS)[:MAX_SKILLS]
        ws.append([
            a["activity_id"], a["activity_name"], int(a["level"]) if a.get("level") else "",
            a.get("parent_process_id", ""), a.get("parent_process_name", ""),
            *skill_cols,
            len(rows),
            ", ".join(core_names) if core_names else "",
            a.get("description", ""),
        ])


def _build_rubric_tab(wb: Workbook, rubric_path: Path) -> None:
    ws = wb.create_sheet("Rubric")
    if not rubric_path.exists():
        ws.append(["(rubric.md not found)"])
        return
    for line in rubric_path.read_text(encoding="utf-8").splitlines():
        ws.append([line])


def _build_audit_tab(wb: Workbook, rows: list[dict]) -> None:
    ws = wb.create_sheet("Audit")
    ws.append(common.MAPPING_COLUMNS)
    rows_sorted = sorted(rows, key=lambda r: r["mapping_id"])
    for r in rows_sorted:
        ws.append([r.get(c, "") for c in common.MAPPING_COLUMNS])


def export(data_dir: Path, output_path: Path, *, rubric_path: Path | None = None, include_proposed: bool = False) -> None:
    skills = common.read_csv(data_dir / "lightcast_hr_skills.csv")
    activities = common.read_csv(data_dir / "apqc_hcm_activities.csv")
    mapping = common.read_csv(data_dir / "mapping_hr.csv")
    rubric_path = rubric_path or (data_dir / "rubric.md")

    skills_by_id = {s["skill_id"]: s for s in skills}
    show_statuses = {"Accepted", "Proposed"} if include_proposed else {"Accepted"}
    accepted = [r for r in mapping if r["status"] in show_statuses]
    audit_statuses = {"Accepted", "Rejected", "Proposed"} if include_proposed else {"Accepted", "Rejected"}
    audit_rows = [r for r in mapping if r["status"] in audit_statuses]
    activities_sorted = sorted(activities, key=lambda a: a["activity_id"])

    wb = Workbook()
    wb.remove(wb.active)
    _build_hcm_tab(wb, activities_sorted, skills_by_id, accepted)
    _build_rubric_tab(wb, rubric_path)
    _build_audit_tab(wb, audit_rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export the HR mapping workbook.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("outputs/apqc_hr_with_mappings.xlsx"))
    parser.add_argument("--include-proposed", action="store_true",
                        help="Include Proposed-status rows in the output (for pre-review colleague sessions)")
    args = parser.parse_args(argv)
    export(args.data_dir, args.out, rubric_path=args.data_dir / "rubric.md",
           include_proposed=args.include_proposed)
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
