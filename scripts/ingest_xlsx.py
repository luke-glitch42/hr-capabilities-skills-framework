"""Ingest source xlsx files into canonical CSVs.

Named extension seams (per spec §8):
- ingest_lightcast_hr: Lightcast HR-specific filter + column mapping
- ingest_apqc_hcm: APQC HCM tab 7.0 + Level-4 filter + column mapping

Adding a new function (e.g., finance) requires authoring sibling functions
following the same shape (e.g., ingest_lightcast_finance, ingest_apqc_finance)
and wiring them into the CLI dispatch in main().
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import load_workbook

from scripts import common


def ingest_lightcast_hr(xlsx_path: Path) -> list[dict]:
    """Read Lightcast Skills Framework xlsx, filter to category 'Human Resources'.

    Source columns expected: skillId, skillName, categoryName, subcategoryName, description, url
    Returns rows in canonical schema (LIGHTCAST_COLUMNS).
    """
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    ws = wb.active  # Lightcast workbook has the skills on the first/active sheet

    headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
    col = {name: idx for idx, name in enumerate(headers)}

    seen_ids: set[str] = set()
    rows: list[dict] = []
    for raw in ws.iter_rows(min_row=2, values_only=True):
        if raw[col["categoryName"]] != "Human Resources":
            continue
        lc_id = raw[col["skillId"]]
        skill_name = (raw[col["skillName"]] or "").strip()
        category = raw[col["categoryName"]]
        sid = common.derive_skill_id(
            skill_name, category,
            lightcast_id=str(lc_id).strip() if lc_id else None,
        )
        if sid in seen_ids:
            raise ValueError(f"Duplicate skill_id '{sid}' for skill '{skill_name}'")
        seen_ids.add(sid)
        rows.append({
            "skill_id": sid,
            "skill_name": skill_name,
            "category": category,
            "subcategory": (raw[col["subcategoryName"]] or "") if "subcategoryName" in col else "",
            "description": (raw[col["description"]] or "") if "description" in col else "",
            "lightcast_url": (raw[col["url"]] or "") if "url" in col else "",
        })
    wb.close()
    return rows


def ingest_apqc_hcm(xlsx_path: Path) -> list[dict]:
    """Read APQC PCF xlsx tab '7.0', filter to Level==4."""
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    if "7.0" not in wb.sheetnames:
        raise ValueError(f"APQC workbook missing tab '7.0' (found {wb.sheetnames!r})")
    ws = wb["7.0"]

    headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
    col = {name: idx for idx, name in enumerate(headers)}

    rows: list[dict] = []
    for raw in ws.iter_rows(min_row=2, values_only=True):
        level = raw[col["level"]]
        if level != 4:
            continue
        activity_id = str(raw[col["activity_id"]]).strip()
        if "__" in activity_id:
            raise ValueError(f"activity_id contains reserved '__': {activity_id!r}")
        rows.append({
            "activity_id": activity_id,
            "activity_name": (raw[col["activity_name"]] or "").strip(),
            "level": int(level),
            "parent_process_id": str(raw[col["parent_id"]] or "") if "parent_id" in col else "",
            "parent_process_name": (raw[col["parent_name"]] or "") if "parent_name" in col else "",
            "description": (raw[col["description"]] or "") if "description" in col else "",
        })
    wb.close()
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest source xlsx into canonical CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"],
                        help="Function to ingest (Phase 1.0 supports 'hr' only)")
    parser.add_argument("--lightcast", type=Path, required=True, help="Path to Lightcast xlsx")
    parser.add_argument("--apqc", type=Path, required=True, help="Path to APQC xlsx")
    parser.add_argument("--out-dir", type=Path, default=Path("data"), help="Output CSV directory")
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.function == "hr":
        skill_rows = ingest_lightcast_hr(args.lightcast)
        common.write_csv(args.out_dir / "lightcast_hr_skills.csv", common.LIGHTCAST_COLUMNS, skill_rows)
        activity_rows = ingest_apqc_hcm(args.apqc)
        common.write_csv(args.out_dir / "apqc_hcm_activities.csv", common.APQC_COLUMNS, activity_rows)
        print(f"Wrote {len(skill_rows)} skill rows, {len(activity_rows)} activity rows to {args.out_dir}")
    else:
        raise NotImplementedError(f"Function '{args.function}' not supported in Phase 1.0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
