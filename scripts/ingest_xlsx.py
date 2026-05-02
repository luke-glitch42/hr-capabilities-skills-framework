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


_APQC_COL_ALIASES = {
    # Real APQC xlsx column names → internal names
    "Hierarchy ID": "activity_id",
    "Level": "level",
    "Name": "activity_name",
    "Element Description": "description",
    # Synthetic/already-normalized names (pass-through)
    "activity_id": "activity_id",
    "level": "level",
    "activity_name": "activity_name",
    "parent_id": "parent_id",
    "parent_name": "parent_name",
    "description": "description",
}


def ingest_apqc_hcm(xlsx_path: Path) -> list[dict]:
    """Read APQC PCF xlsx tab '7.0', filter to Level==4.

    Handles both the real APQC xlsx column names (e.g. 'Hierarchy ID', 'Level', 'Name')
    and the synthetic fixture column names (lowercase 'activity_id', 'level', etc.).
    When real xlsx lacks parent_id/parent_name columns, derives them from Hierarchy ID.
    """
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    if "7.0" not in wb.sheetnames:
        raise ValueError(f"APQC workbook missing tab '7.0' (found {wb.sheetnames!r})")
    ws = wb["7.0"]

    raw_headers = [str(c.value) if c.value is not None else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
    norm_headers = [_APQC_COL_ALIASES.get(h, h) for h in raw_headers]
    col = {name: idx for idx, name in enumerate(norm_headers)}

    # Read all data rows into memory for two-pass parent lookup
    all_rows = list(ws.iter_rows(min_row=2, values_only=True))
    wb.close()

    # Build hierarchy_id → name lookup (for parent name resolution on real xlsx)
    hier_to_name: dict[str, str] = {}
    if "activity_id" in col and "activity_name" in col:
        for raw in all_rows:
            hier_id = str(raw[col["activity_id"]]).strip() if raw[col["activity_id"]] else ""
            name = (raw[col["activity_name"]] or "").strip()
            if hier_id:
                hier_to_name[hier_id] = name

    rows: list[dict] = []
    for raw in all_rows:
        level = raw[col["level"]]
        if level != 4:
            continue
        activity_id = str(raw[col["activity_id"]]).strip()
        if "__" in activity_id:
            raise ValueError(f"activity_id contains reserved '__': {activity_id!r}")

        if "parent_id" in col:
            parent_id = str(raw[col["parent_id"]] or "").strip()
        else:
            # Derive from Hierarchy ID: "7.1.1.1" → "7.1.1"
            parts = activity_id.rsplit(".", 1)
            parent_id = parts[0] if len(parts) > 1 else ""

        if "parent_name" in col:
            parent_name = (raw[col["parent_name"]] or "").strip()
        else:
            parent_name = hier_to_name.get(parent_id, "")

        rows.append({
            "activity_id": activity_id,
            "activity_name": (raw[col["activity_name"]] or "").strip(),
            "level": int(level),
            "parent_process_id": parent_id,
            "parent_process_name": parent_name,
            "description": (raw[col["description"]] or "").strip() if "description" in col else "",
        })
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
