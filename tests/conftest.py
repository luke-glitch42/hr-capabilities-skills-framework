"""Shared fixtures for HR mapping POC tests."""
from __future__ import annotations

from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def project_root() -> Path:
    return PROJECT_ROOT


@pytest.fixture
def synthetic_lightcast_xlsx(tmp_path: Path) -> Path:
    """Build a tiny Lightcast-shaped xlsx with 4 HR rows + 2 non-HR rows.

    HR-filtered ingest must yield exactly 4 rows.
    """
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Skills"
    ws.append(["skillId", "skillName", "categoryName", "subcategoryName", "description", "url"])
    ws.append(["lc-001", "Talent Acquisition", "Human Resources", "Recruiting", "Sourcing/screening candidates.", "https://example.com/lc-001"])
    ws.append(["lc-002", "Workforce Analytics", "Human Resources", "Analytics", "Quantitative HR analysis.", "https://example.com/lc-002"])
    ws.append([None, "Compensation Design", "Human Resources", "Total Rewards", "Pay structures.", "https://example.com/c"])
    ws.append([None, "Performance Management", "Human Resources", "Talent Development", "Goal-setting and review.", ""])
    ws.append(["lc-099", "Financial Modeling", "Finance", "FP&A", "DCF/forecasts.", ""])
    ws.append(["lc-100", "Java Programming", "Information Technology", "Software", "JVM languages.", ""])

    out = tmp_path / "lightcast_synth.xlsx"
    wb.save(out)
    return out


@pytest.fixture
def synthetic_apqc_xlsx(tmp_path: Path) -> Path:
    """Build a tiny APQC-shaped xlsx with tab '7.0' containing 3 L4 rows + 2 non-L4 rows.

    HCM Level-4 ingest must yield exactly 3 rows.
    """
    from openpyxl import Workbook

    wb = Workbook()
    default = wb.active
    wb.remove(default)
    ws = wb.create_sheet("7.0")
    ws.append(["activity_id", "activity_name", "level", "parent_id", "parent_name", "description"])
    ws.append(["7.1.1.1", "Recruit candidates", 4, "7.1.1", "Acquire/Source talent", "Sourcing inbound and outbound."])
    ws.append(["7.1.1.2", "Screen candidates", 4, "7.1.1", "Acquire/Source talent", "Initial screen + filter."])
    ws.append(["7.2.3.1", "Process payroll", 4, "7.2.3", "Reward/Retain employees", "Run payroll cycle."])
    ws.append(["7.1", "Acquire talent", 2, "7", "Develop and Manage Human Capital", "L2 parent."])
    ws.append(["7.1.1", "Source talent", 3, "7.1", "Acquire talent", "L3 parent."])

    out = tmp_path / "apqc_synth.xlsx"
    wb.save(out)
    return out
