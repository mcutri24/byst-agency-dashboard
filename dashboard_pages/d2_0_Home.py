"""
BYST Agency Dashboard — D2 Home page.
"""
from __future__ import annotations

import streamlit as st

from components.theme import (
    BYST_BRIGHT,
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
    _get_mtime,
    extract_date_from_filename,
    list_d2_weekly_logs,
    list_d2_weekly_reports,
    load_d2_weekly_prospects,
    parse_pipeline_log,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("D2 PROSPECT INTEL", "Division II analytics")

# ---------------------------------------------------------------------------
# 1. Summary Cards
# ---------------------------------------------------------------------------
col1, col2 = st.columns(2)

# Card 1 — Total D2 Players
with col1:
    d2_reports = list_d2_weekly_reports()
    if d2_reports:
        latest = d2_reports[0]
        try:
            from components.data_loaders import load_d2_weekly_all_players
            df_all = load_d2_weekly_all_players(str(latest), _get_mtime(latest))
            report_date = extract_date_from_filename(latest) or "unknown"
            st.markdown(
                metric_card(
                    str(len(df_all)),
                    "D2 Players Tracked",
                    f"Latest report &middot; {report_date}",
                ),
                unsafe_allow_html=True,
            )
        except Exception:
            st.markdown(
                metric_card("--", "D2 Players Tracked", "Error loading report"),
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            metric_card("--", "D2 Players Tracked", "No reports available"),
            unsafe_allow_html=True,
        )

# Card 2 — D2 Prospects Ranked
with col2:
    if d2_reports:
        latest = d2_reports[0]
        try:
            df_prospects = load_d2_weekly_prospects(str(latest), _get_mtime(latest))
            report_date = extract_date_from_filename(latest) or "unknown"
            st.markdown(
                metric_card(
                    str(len(df_prospects)),
                    "Prospects Ranked",
                    f"Top 500 by TVS &middot; {report_date}",
                ),
                unsafe_allow_html=True,
            )
        except Exception:
            st.markdown(
                metric_card("--", "Prospects Ranked", "Error loading prospects"),
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            metric_card("--", "Prospects Ranked", "No reports available"),
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# 2. Pipeline Status
# ---------------------------------------------------------------------------
section_header("D2 Pipeline Status")

d2_logs = list_d2_weekly_logs()

if not d2_logs:
    st.markdown(
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
        f'background:rgba(255,255,255,0.22);margin-right:6px;vertical-align:middle;"></span>'
        f'<strong>D2 Weekly Pipeline</strong> &mdash; <span style="color:{TEXT_DIM};">Never run</span>',
        unsafe_allow_html=True,
    )
else:
    log = parse_pipeline_log(str(d2_logs[0]))
    all_passed = all(s["passed"] for s in log["steps"]) if log["steps"] else False
    is_green = log["completed"] and all_passed
    dot_color = GREEN if is_green else RED

    last_time = log.get("end_time") or log.get("start_time") or "unknown"
    st.markdown(
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
        f'background:{dot_color};margin-right:6px;vertical-align:middle;"></span>'
        f'<strong>D2 Weekly Pipeline</strong> &mdash; Last: {last_time}',
        unsafe_allow_html=True,
    )

    for step in log["steps"]:
        if step["passed"]:
            icon = f'<span style="color:{GREEN};">&#10003;</span>'
        else:
            icon = f'<span style="color:{RED};">&#10007;</span>'
        st.markdown(
            f'&nbsp;&nbsp;&nbsp;&nbsp;{icon} {step["name"]}',
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# 3. Recent Reports
# ---------------------------------------------------------------------------
section_header("Recent D2 Reports")

if d2_reports:
    for rp in d2_reports[:5]:
        d = extract_date_from_filename(rp) or "unknown"
        badge_bg = f"rgba(123,47,255,0.18)"
        badge_fg = BYST_BRIGHT
        st.markdown(
            f'<div style="margin-bottom:0.45rem;">'
            f'<span style="color:{TEXT_DIM};font-size:0.78rem;font-family:Consolas,monospace;">{d}</span> '
            f'<span style="display:inline-block;padding:0.12rem 0.5rem;border-radius:999px;'
            f'font-size:0.68rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;'
            f'background:{badge_bg};color:{badge_fg};margin:0 0.4rem;">WEEKLY</span> '
            f'<span style="font-size:0.85rem;">D2 weekly stats report generated</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        f'<div style="color:{TEXT_DIM};font-size:0.85rem;">No D2 reports generated yet.</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
page_footer()
