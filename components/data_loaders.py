"""
BYST Agency Dashboard — Cached data loaders for all pipeline artefacts.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Base path — project root (one parent up from components/)
# ---------------------------------------------------------------------------
BASE: Path = Path(__file__).resolve().parents[1]

REPORTS_DIR = BASE / "data" / "reports"
AGENTS_DIR = BASE / "data" / "agents"
SNAPSHOTS_DIR = AGENTS_DIR / "weekly_snapshots"
LOGS_DIR = BASE / "data" / "logs"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _skip_temp(files: list[Path]) -> list[Path]:
    """Filter out Excel temp files (prefixed with ~$)."""
    return [f for f in files if not f.name.startswith("~$")]


def _get_mtime(path: str | Path) -> float:
    """Return the last-modified time of *path*."""
    return os.path.getmtime(path)


_DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
_DATE_COMPACT_RE = re.compile(r"(\d{8})")


def extract_date_from_filename(path: str | Path) -> str | None:
    """Extract a YYYY-MM-DD or YYYYMMDD date string from a filename.

    Returns the matched string (always YYYY-MM-DD when possible) or ``None``.
    """
    name = Path(path).name
    m = _DATE_RE.search(name)
    if m:
        return m.group(1)
    m = _DATE_COMPACT_RE.search(name)
    if m:
        raw = m.group(1)
        return f"{raw[:4]}-{raw[4:6]}-{raw[6:]}"
    return None


# ---------------------------------------------------------------------------
# File listing helpers (newest first)
# ---------------------------------------------------------------------------

def list_daily_reports() -> list[Path]:
    """Return Daily_Top_Performers Excel files, newest first."""
    if not REPORTS_DIR.exists():
        return []
    files = _skip_temp(sorted(REPORTS_DIR.glob("Daily_Top_Performers_*.xlsx"), reverse=True))
    return files


def list_weekly_reports() -> list[Path]:
    """Return Weekly_DI_Stats Excel files, newest first."""
    if not REPORTS_DIR.exists():
        return []
    files = _skip_temp(sorted(REPORTS_DIR.glob("Weekly_DI_Stats_*.xlsx"), reverse=True))
    return files


def list_weekly_snapshots() -> list[Path]:
    """Return weekly prospect snapshot JSON files, newest first."""
    if not SNAPSHOTS_DIR.exists():
        return []
    return sorted(SNAPSHOTS_DIR.glob("prospects_*.json"), reverse=True)


def list_audit_files() -> list[Path]:
    """Return weekly audit JSON files, newest first."""
    if not AGENTS_DIR.exists():
        return []
    return sorted(AGENTS_DIR.glob("weekly_audit_*.json"), reverse=True)


def list_daily_logs() -> list[Path]:
    """Return daily pipeline log files, newest first."""
    if not LOGS_DIR.exists():
        return []
    return sorted(LOGS_DIR.glob("daily_performers_*.log"), reverse=True)


def list_weekly_logs() -> list[Path]:
    """Return weekly pipeline log files, newest first."""
    if not LOGS_DIR.exists():
        return []
    return sorted(LOGS_DIR.glob("weekly_report_*.log"), reverse=True)


# ---------------------------------------------------------------------------
# D2 file listing helpers
# ---------------------------------------------------------------------------

def list_d2_weekly_reports() -> list[Path]:
    """Return Weekly_D2_Stats Excel files, newest first."""
    if not REPORTS_DIR.exists():
        return []
    return _skip_temp(sorted(REPORTS_DIR.glob("Weekly_D2_Stats_*.xlsx"), reverse=True))


def list_d2_weekly_logs() -> list[Path]:
    """Return D2 weekly pipeline log files, newest first."""
    if not LOGS_DIR.exists():
        return []
    return sorted(LOGS_DIR.glob("weekly_d2_*.log"), reverse=True)


D2_SNAPSHOTS_DIR = AGENTS_DIR / "d2_weekly_snapshots"


def list_d2_audit_files() -> list[Path]:
    """Return D2 weekly audit JSON files, newest first."""
    if not AGENTS_DIR.exists():
        return []
    return sorted(AGENTS_DIR.glob("d2_weekly_audit_*.json"), reverse=True)


def list_d2_snapshots() -> list[Path]:
    """Return D2 weekly prospect snapshot JSON files, newest first."""
    if not D2_SNAPSHOTS_DIR.exists():
        return []
    return sorted(D2_SNAPSHOTS_DIR.glob("d2_prospects_*.json"), reverse=True)


# ---------------------------------------------------------------------------
# Excel loaders (ttl=None — bust via _mtime param)
# ---------------------------------------------------------------------------

@st.cache_data(ttl=None)
def load_daily_report(path: str, _mtime: float) -> pd.DataFrame:
    """Load a Daily Top Performers Excel file (sheet 0)."""
    return pd.read_excel(path, sheet_name=0)


@st.cache_data(ttl=None)
def load_weekly_all_players(path: str, _mtime: float) -> pd.DataFrame:
    """Load the 'All Players' sheet (sheet 0) from a Weekly DI Stats file."""
    return pd.read_excel(path, sheet_name=0)


@st.cache_data(ttl=None)
def load_weekly_prospects_excel(path: str, _mtime: float) -> pd.DataFrame:
    """Load the 'Prospects' sheet from a Weekly DI Stats file."""
    return pd.read_excel(path, sheet_name="Prospects")


@st.cache_data(ttl=None)
def load_d2_weekly_all_players(path: str, _mtime: float) -> pd.DataFrame:
    """Load sheet 0 from a Weekly D2 Stats file."""
    return pd.read_excel(path, sheet_name=0)


@st.cache_data(ttl=None)
def load_d2_weekly_prospects(path: str, _mtime: float) -> pd.DataFrame:
    """Load the 'Prospects' sheet from a Weekly D2 Stats file."""
    return pd.read_excel(path, sheet_name="Prospects")


# ---------------------------------------------------------------------------
# JSON loaders (ttl=60s)
# ---------------------------------------------------------------------------

@st.cache_data(ttl=60)
def load_audit(path: str) -> dict[str, Any]:
    """Load a weekly audit JSON file."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(ttl=60)
def load_snapshot(path: str) -> dict[str, Any]:
    """Load a weekly prospect snapshot JSON file."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(ttl=60)
def load_daily_accumulator() -> dict[str, Any]:
    """Load the daily accumulator JSON."""
    p = AGENTS_DIR / "daily_accumulator.json"
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(ttl=60)
def load_audit_history() -> dict[str, Any]:
    """Load the audit history JSON."""
    p = AGENTS_DIR / "audit_history.json"
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(ttl=60)
def load_d2_audit(path: str) -> dict[str, Any]:
    """Load a D2 weekly audit JSON file."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(ttl=60)
def load_d2_audit_history() -> dict[str, Any]:
    """Load the D2 audit history JSON."""
    p = AGENTS_DIR / "d2_audit_history.json"
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Pipeline log parser
# ---------------------------------------------------------------------------

def _extract_timestamp(line: str) -> str | None:
    """Extract the text between the first pair of square brackets in *line*."""
    m = re.search(r"\[([^\]]+)\]", line)
    return m.group(1) if m else None


@st.cache_data(ttl=60)
def parse_pipeline_log(path: str) -> dict[str, Any]:
    """Parse a pipeline log file into a structured dict.

    Returns::

        {
            "started": bool,
            "completed": bool,
            "start_time": str | None,
            "end_time": str | None,
            "steps": [{"name": str, "exit_code": int | None, "passed": bool}, ...],
        }
    """
    result: dict[str, Any] = {
        "started": False,
        "completed": False,
        "start_time": None,
        "end_time": None,
        "steps": [],
    }

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError:
        return result

    current_step: dict[str, Any] | None = None

    for line in lines:
        stripped = line.strip()

        if "PIPELINE START" in stripped:
            # Reset on each PIPELINE START so only the last run counts
            result["started"] = True
            result["completed"] = False
            result["start_time"] = _extract_timestamp(stripped)
            result["end_time"] = None
            result["steps"] = []
            current_step = None
            continue

        if "PIPELINE COMPLETE" in stripped:
            result["completed"] = True
            result["end_time"] = _extract_timestamp(stripped)
            continue

        # Step line: "[timestamp] Step N: description..."
        step_m = re.search(r"Step\s+\d+:\s+(.+)", stripped)
        if step_m:
            current_step = {
                "name": step_m.group(1).rstrip("."),
                "exit_code": None,
                "passed": False,
            }
            result["steps"].append(current_step)
            continue

        # Exit code line: "[timestamp] Exit code: N"
        exit_m = re.search(r"Exit code:\s*(\d+)", stripped)
        if exit_m and current_step is not None:
            code = int(exit_m.group(1))
            current_step["exit_code"] = code
            current_step["passed"] = code == 0
            current_step = None
            continue

    return result
