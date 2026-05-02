"""Build a transient SQLite index from the canonical CSVs (regenerable, gitignored)."""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

from scripts import common


_TABLES = {
    "lightcast_hr_skills": common.LIGHTCAST_COLUMNS,
    "apqc_hcm_activities": common.APQC_COLUMNS,
    "mapping_hr": common.MAPPING_COLUMNS,
}


def build(data_dir: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    try:
        for table, cols in _TABLES.items():
            cols_def = ", ".join(f'"{c}" TEXT' for c in cols)
            conn.execute(f'CREATE TABLE "{table}" ({cols_def})')
            csv_path = data_dir / f"{table}.csv"
            if not csv_path.exists():
                continue
            rows = common.read_csv(csv_path)
            placeholders = ", ".join("?" for _ in cols)
            conn.executemany(
                f'INSERT INTO "{table}" VALUES ({placeholders})',
                [tuple(r.get(c, "") for c in cols) for r in rows],
            )
        conn.commit()
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build SQLite index from canonical CSVs.")
    parser.add_argument("--function", default="hr", choices=["hr"])
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--db", type=Path, default=Path("data/index.sqlite"))
    args = parser.parse_args(argv)
    build(args.data_dir, args.db)
    print(f"Wrote {args.db}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
