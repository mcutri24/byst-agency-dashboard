"""
BYST Agency Dashboard — Daily Performers: single-game standouts.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from components.theme import (
    EXCEL_GREEN_BG,
    EXCEL_GREEN_FG,
    EXCEL_LIGHT_GREEN_BG,
    TEXT_MUTED,
    inject_css,
    page_footer,
    page_header,
    page_title,
    section_header,
)
from components.data_loaders import (
    _get_mtime,
    extract_date_from_filename,
    list_daily_reports,
    load_daily_report,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("DAILY PERFORMERS", "Single-game standouts")

# ---------------------------------------------------------------------------
# Data source
# ---------------------------------------------------------------------------
reports = list_daily_reports()

if not reports:
    st.info("No daily performer reports found.")
    page_footer()
    st.stop()

# Build date -> path mapping
date_map: dict[str, str] = {}
for rp in reports:
    d = extract_date_from_filename(rp) or rp.stem
    date_map[d] = str(rp)

dates = list(date_map.keys())

# ---------------------------------------------------------------------------
# Date selector
# ---------------------------------------------------------------------------
selected_date = st.selectbox("Report Date", dates, index=0)
path = date_map[selected_date]
df = load_daily_report(path, _get_mtime(path))

if df.empty:
    st.warning(f"Report for {selected_date} is empty.")
    page_footer()
    st.stop()

total_rows = len(df)

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

with c1:
    confs = ["All"] + sorted(df["Conf"].dropna().unique().tolist())
    sel_conf = st.selectbox("Conference", confs, index=0)

with c2:
    classes = ["All", "Fr", "So"]
    sel_class = st.selectbox("Class", classes, index=0)

with c3:
    positions = ["All"] + sorted(df["Pos"].dropna().unique().tolist())
    sel_pos = st.selectbox("Position", positions, index=0)

with c4:
    min_score = st.slider("Min Score", 0, 100, 0, step=5)

# Apply filters
filtered = df.copy()
if sel_conf != "All":
    filtered = filtered[filtered["Conf"] == sel_conf]
if sel_class != "All":
    filtered = filtered[filtered["Class"] == sel_class]
if sel_pos != "All":
    filtered = filtered[filtered["Pos"] == sel_pos]
if min_score > 0 and "Score" in filtered.columns:
    filtered = filtered[filtered["Score"] >= min_score]

section_header(f"Top Performers — {selected_date}")

# ---------------------------------------------------------------------------
# Conditional formatting via Pandas Styler
# ---------------------------------------------------------------------------


def _style_pts(val):
    """PTS conditional formatting matching Excel."""
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 25:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if v >= 18:
        return f"background-color: {EXCEL_LIGHT_GREEN_BG}; color: #333"
    return ""


# Build styled dataframe
styled = filtered.style
if "PTS" in filtered.columns:
    styled = styled.map(_style_pts, subset=["PTS"])

# ---------------------------------------------------------------------------
# Column config — match Excel number formats
# ---------------------------------------------------------------------------
col_cfg: dict = {
    "Rank": st.column_config.NumberColumn(format="%d"),
    "Score": st.column_config.NumberColumn(format="%.1f"),
    "MIN": st.column_config.NumberColumn(format="%d"),
    "PTS": st.column_config.NumberColumn(format="%d"),
    "REB": st.column_config.NumberColumn(format="%d"),
    "AST": st.column_config.NumberColumn(format="%d"),
    "STL": st.column_config.NumberColumn(format="%d"),
    "BLK": st.column_config.NumberColumn(format="%d"),
    "FG%": st.column_config.NumberColumn(format="%.1f%%"),
    "TO": st.column_config.NumberColumn(format="%d"),
    "Szn PPG": st.column_config.NumberColumn(format="%.1f"),
    "TVS": st.column_config.NumberColumn(format="%.1f"),
}

# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------
st.dataframe(
    styled,
    hide_index=True,
    use_container_width=True,
    height=700,
    column_config=col_cfg,
)

# Footer info
st.markdown(
    f'<div style="color:{TEXT_MUTED};font-size:0.75rem;margin-top:0.5rem;">'
    f"Showing {len(filtered)} of {total_rows} performers &middot; "
    f"MIN &ge; 10, Score &ge; 10 &middot; {selected_date}"
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
