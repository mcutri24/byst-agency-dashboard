"""
BYST Agency Dashboard — Home page: "PROSPECT INTEL / Where it begins."
"""
from __future__ import annotations

import streamlit as st

from components.theme import (
    BYST,
    BYST_BRIGHT,
    GOLD,
    GREEN,
    RED,
    TEXT_DIM,
    TEXT_MUTED,
    inject_css,
    metric_card,
    page_footer,
    page_header,
    page_title,
    section_header,
)
from components.data_loaders import (
    extract_date_from_filename,
    list_audit_files,
    list_daily_logs,
    list_daily_reports,
    list_weekly_logs,
    list_weekly_snapshots,
    load_audit,
    load_audit_history,
    load_snapshot,
    parse_pipeline_log,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("PROSPECT INTEL", "Where it begins.")

# ---------------------------------------------------------------------------
# 1. Summary Cards
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2)

# Card 1 — High Priority Flags
with col1:
    audit_files = list_audit_files()
    if audit_files:
        audit_data = load_audit(str(audit_files[0]))
        summary = audit_data.get("summary", {})
        high_priority = summary.get("high_priority", 0)
        total_flags = summary.get("total_flags", summary.get("total", 0))
        audit_date = extract_date_from_filename(audit_files[0]) or "unknown"
        st.markdown(
            metric_card(
                str(high_priority),
                "High Priority Flags",
                f"{total_flags} total flags &middot; {audit_date}",
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            metric_card("--", "High Priority Flags", "No audit data available"),
            unsafe_allow_html=True,
        )

# Card 2 — Prospects Tracked
with col2:
    snapshot_files = list_weekly_snapshots()
    if snapshot_files:
        snap_data = load_snapshot(str(snapshot_files[0]))
        prospects = snap_data.get("prospects", snap_data if isinstance(snap_data, list) else [])
        snap_date = extract_date_from_filename(snapshot_files[0]) or "unknown"
        st.markdown(
            metric_card(
                str(len(prospects)),
                "Prospects Tracked",
                f"Latest run &middot; {snap_date}",
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            metric_card("--", "Prospects Tracked", "No snapshot data available"),
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# 2. Pipeline Status
# ---------------------------------------------------------------------------
section_header("Pipeline Status")


def _render_pipeline(label: str, log_files: list) -> None:
    """Render a single pipeline's status block."""
    if not log_files:
        st.markdown(
            f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
            f'background:rgba(255,255,255,0.22);margin-right:6px;vertical-align:middle;"></span>'
            f'<strong>{label}</strong> &mdash; <span style="color:{TEXT_DIM};">Never run</span>',
            unsafe_allow_html=True,
        )
        return

    log = parse_pipeline_log(str(log_files[0]))
    all_passed = all(s["passed"] for s in log["steps"]) if log["steps"] else False
    is_green = log["completed"] and all_passed
    dot_color = GREEN if is_green else RED

    last_time = log.get("end_time") or log.get("start_time") or "unknown"
    st.markdown(
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
        f'background:{dot_color};margin-right:6px;vertical-align:middle;"></span>'
        f'<strong>{label}</strong> &mdash; Last: {last_time}',
        unsafe_allow_html=True,
    )

    # Step details
    for step in log["steps"]:
        if step["passed"]:
            icon = f'<span style="color:{GREEN};">&#10003;</span>'
        else:
            icon = f'<span style="color:{RED};">&#10007;</span>'
        st.markdown(
            f'&nbsp;&nbsp;&nbsp;&nbsp;{icon} {step["name"]}',
            unsafe_allow_html=True,
        )


daily_logs = list_daily_logs()
weekly_logs = list_weekly_logs()

p1, p2 = st.columns(2)
with p1:
    _render_pipeline("Daily Pipeline", daily_logs)
with p2:
    _render_pipeline("Weekly Pipeline", weekly_logs)

# ---------------------------------------------------------------------------
# 3. Recent Agent Activity
# ---------------------------------------------------------------------------
section_header("Recent Agent Activity")

events: list[tuple[str, str, str]] = []  # (date, badge_type, description)

# Audit events (up to 4)
for af in list_audit_files()[:4]:
    try:
        a = load_audit(str(af))
        s = a.get("summary", {})
        total = s.get("total_flags", s.get("total", 0))
        high = s.get("high_priority", 0)
        d = extract_date_from_filename(af) or "unknown"
        events.append((d, "WEEKLY", f"Audit complete: {total} flags ({high} high priority)"))
    except Exception:
        pass

# Daily report events (up to 5)
for dr in list_daily_reports()[:5]:
    d = extract_date_from_filename(dr) or "unknown"
    events.append((d, "DAILY", "Daily top performers report generated"))

# Audit history — archived weeks (up to 3)
try:
    history = load_audit_history()
    archived = history.get("archived_weeks", [])
    for aw in archived[:3]:
        d = aw.get("audit_date") or "unknown"
        n = aw.get("player_count", "?")
        events.append((d, "WEEKLY", f"Archived {n} daily performers for audit"))
except Exception:
    pass

# Sort descending by date, top 10
events.sort(key=lambda e: e[0], reverse=True)
events = events[:10]

if events:
    for date_str, badge_type, desc in events:
        if badge_type == "WEEKLY":
            badge_bg = f"rgba(123,47,255,0.18)"
            badge_fg = BYST_BRIGHT
        else:  # DAILY
            badge_bg = f"rgba(255,215,0,0.15)"
            badge_fg = GOLD
        st.markdown(
            f'<div style="margin-bottom:0.45rem;">'
            f'<span style="color:{TEXT_DIM};font-size:0.78rem;font-family:Consolas,monospace;">{date_str}</span> '
            f'<span style="display:inline-block;padding:0.12rem 0.5rem;border-radius:999px;'
            f'font-size:0.68rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;'
            f'background:{badge_bg};color:{badge_fg};margin:0 0.4rem;">{badge_type}</span> '
            f'<span style="font-size:0.85rem;">{desc}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        f'<div style="color:{TEXT_DIM};font-size:0.85rem;">No agent activity recorded yet.</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
page_footer()
