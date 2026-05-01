"""Shared schema constants and helpers for the HR mapping pipeline."""
from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path
from typing import Iterable


LIGHTCAST_COLUMNS: list[str] = [
    "skill_id", "skill_name", "category", "subcategory", "description", "lightcast_url",
]

APQC_COLUMNS: list[str] = [
    "activity_id", "activity_name", "level", "parent_process_id", "parent_process_name", "description",
]

MAPPING_COLUMNS: list[str] = [
    "mapping_id", "activity_id", "skill_id",
    "relevance", "centrality", "status", "rationale",
    "proposed_by", "proposed_date", "reviewed_by", "review_date",
]

RELEVANCE_VALUES: set[str] = {"High", "Med", "Low"}
CENTRALITY_VALUES: set[str] = {"Core", "Supporting"}
STATUS_VALUES: set[str] = {"Proposed", "Accepted", "Rejected", "NeedsReview"}
RATIONALE_REQUIRED_STATUSES: set[str] = {"Accepted", "Rejected", "NeedsReview"}

AGENT_PROPOSER_PREFIX = "agent:"
HUMAN_PROPOSER_PREFIX = "human:"

_WHITESPACE_RE = re.compile(r"\s+")


def _normalize_name(s: str) -> str:
    return _WHITESPACE_RE.sub(" ", s.strip()).lower()


def derive_skill_id(skill_name: str, category: str, *, lightcast_id: str | None) -> str:
    """Per spec §5.1: lc_<lightcast_id> when present; else lc_<sha256_12(name|category)>."""
    if lightcast_id:
        sid = f"lc_{lightcast_id}"
    else:
        key = f"{_normalize_name(skill_name)}|{category}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
        sid = f"lc_{digest}"
    if "__" in sid:
        raise ValueError(f"skill_id contains reserved '__': {sid!r}")
    return sid


def derive_mapping_id(activity_id: str, skill_id: str) -> str:
    """Per spec §5.3: <activity_id>__<skill_id>; both components must not contain '__'."""
    if "__" in activity_id:
        raise ValueError(f"activity_id contains reserved '__': {activity_id!r}")
    if "__" in skill_id:
        raise ValueError(f"skill_id contains reserved '__': {skill_id!r}")
    return f"{activity_id}__{skill_id}"


def write_csv(path: Path, columns: list[str], rows: Iterable[dict]) -> None:
    """Deterministic CSV write: stable column order, LF line endings, sorted by first column."""
    rows_sorted = sorted(rows, key=lambda r: r[columns[0]])
    with path.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows_sorted)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
