"""
BYST Agency Dashboard — All Players: weekly DI database.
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
    list_weekly_reports,
    load_weekly_all_players,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("ALL PLAYERS", "Weekly DI database")

# ---------------------------------------------------------------------------
# Data source
# ---------------------------------------------------------------------------
reports = list_weekly_reports()

if not reports:
    st.info("No weekly DI stat reports found.")
    page_footer()
    st.stop()

# Build date -> path mapping
date_map: dict[str, str] = {}
for rp in reports:
    d = extract_date_from_filename(rp) or rp.stem
    date_map[d] = str(rp)

dates = list(date_map.keys())

# ---------------------------------------------------------------------------
# Week selector
# ---------------------------------------------------------------------------
selected_date = st.selectbox("Report Week", dates, index=0)
path = date_map[selected_date]
df = load_weekly_all_players(path, _get_mtime(path))

if df.empty:
    st.warning(f"Report for {selected_date} is empty.")
    page_footer()
    st.stop()

total_rows = len(df)

# ---------------------------------------------------------------------------
# Normalize true-percent columns (0-1 range → 0-100)
# FT%, 2PT%, 3PT% use Excel "0.0%" format (stored as 0-1 decimals)
# ---------------------------------------------------------------------------
TRUE_PCT_COLS = ["FT%", "2PT%", "3PT%"]
for col in TRUE_PCT_COLS:
    if col in df.columns:
        if df[col].dropna().max() <= 1.5:
            df[col] = df[col] * 100

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    search_player = st.text_input("Search Player", "")

with c2:
    confs = (
        ["All"] + sorted(df["Conf"].dropna().unique().tolist())
        if "Conf" in df.columns
        else ["All"]
    )
    sel_conf = st.selectbox("Conference", confs, index=0)

with c3:
    tiers = ["All", "High DI", "Strong Mid", "Low Mid", "Low DI"]
    sel_tier = st.selectbox("Tier", tiers, index=0)

with c4:
    if "Class" in df.columns:
        classes = ["All"] + sorted(df["Class"].dropna().unique().tolist())
    else:
        classes = ["All"]
    sel_class = st.selectbox("Class", classes, index=0)

with c5:
    if "Pos" in df.columns:
        positions = ["All"] + sorted(df["Pos"].dropna().unique().tolist())
    else:
        positions = ["All"]
    sel_pos = st.selectbox("Position", positions, index=0)

# Apply filters
filtered = df.copy()

if search_player:
    filtered = filtered[
        filtered["Player"].astype(str).str.contains(search_player, case=False, na=False)
    ]
if sel_conf != "All" and "Conf" in filtered.columns:
    filtered = filtered[filtered["Conf"] == sel_conf]
if sel_tier != "All" and "Tier" in filtered.columns:
    filtered = filtered[filtered["Tier"] == sel_tier]
if sel_class != "All" and "Class" in filtered.columns:
    filtered = filtered[filtered["Class"] == sel_class]
if sel_pos != "All" and "Pos" in filtered.columns:
    filtered = filtered[filtered["Pos"] == sel_pos]

# ---------------------------------------------------------------------------
# Display column ordering — match Excel All Players sheet
# ---------------------------------------------------------------------------
display_order = [
    "Player", "Pos", "Ht", "Wt", "Class", "Team", "Conf", "Tier",
    "Record", "GP", "GS", "Min%", "MPG",
    "PPG", "RPG", "APG", "SPG", "BPG", "3PM PG", "FTM PG",
    "eFG%", "TS%", "FT%", "2PT%", "3PT%", "Usage%", "Shot%", "FT Rate",
    "ORtg", "Ast Rate", "TO Rate", "OR%", "DR%", "Blk%", "Stl%",
    "FC/40", "FD/40",
]
display_cols = [c for c in display_order if c in filtered.columns]
for c in filtered.columns:
    if c not in display_cols:
        display_cols.append(c)

filtered = filtered[display_cols]

section_header(f"All Players — {selected_date}")

# ---------------------------------------------------------------------------
# Conditional formatting via Pandas Styler
# ---------------------------------------------------------------------------


def _style_ppg(val):
    """PPG: green >= 18, light-green 14-17.9."""
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 18:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if v >= 14:
        return f"background-color: {EXCEL_LIGHT_GREEN_BG}; color: #333"
    return ""


def _style_efg(val):
    """eFG%: green >= 55."""
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 55:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    return ""


def _style_usage(val):
    """Usage%: green >= 25."""
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 25:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    return ""


# Apply conditional formatting
styled = filtered.style
if "PPG" in filtered.columns:
    styled = styled.map(_style_ppg, subset=["PPG"])
if "eFG%" in filtered.columns:
    styled = styled.map(_style_efg, subset=["eFG%"])
if "Usage%" in filtered.columns:
    styled = styled.map(_style_usage, subset=["Usage%"])

# ---------------------------------------------------------------------------
# Column config — match Excel number formats
# ---------------------------------------------------------------------------
col_cfg: dict = {
    "GP": st.column_config.NumberColumn(format="%d"),
    "GS": st.column_config.NumberColumn(format="%d"),
    "Wt": st.column_config.NumberColumn(format="%d"),
    "Min%": st.column_config.NumberColumn(format="%.1f%%"),
    "MPG": st.column_config.NumberColumn(format="%.1f"),
    "PPG": st.column_config.NumberColumn(format="%.1f"),
    "RPG": st.column_config.NumberColumn(format="%.1f"),
    "APG": st.column_config.NumberColumn(format="%.1f"),
    "SPG": st.column_config.NumberColumn(format="%.1f"),
    "BPG": st.column_config.NumberColumn(format="%.1f"),
    "3PM PG": st.column_config.NumberColumn(format="%.1f"),
    "FTM PG": st.column_config.NumberColumn(format="%.1f"),
    "eFG%": st.column_config.NumberColumn(format="%.1f%%"),
    "TS%": st.column_config.NumberColumn(format="%.1f%%"),
    "FT%": st.column_config.NumberColumn(format="%.1f%%"),
    "2PT%": st.column_config.NumberColumn(format="%.1f%%"),
    "3PT%": st.column_config.NumberColumn(format="%.1f%%"),
    "Usage%": st.column_config.NumberColumn(format="%.1f%%"),
    "Shot%": st.column_config.NumberColumn(format="%.1f%%"),
    "FT Rate": st.column_config.NumberColumn(format="%.1f%%"),
    "ORtg": st.column_config.NumberColumn(format="%.1f"),
    "Ast Rate": st.column_config.NumberColumn(format="%.1f"),
    "TO Rate": st.column_config.NumberColumn(format="%.1f"),
    "OR%": st.column_config.NumberColumn(format="%.1f%%"),
    "DR%": st.column_config.NumberColumn(format="%.1f%%"),
    "Blk%": st.column_config.NumberColumn(format="%.1f%%"),
    "Stl%": st.column_config.NumberColumn(format="%.1f%%"),
    "FC/40": st.column_config.NumberColumn(format="%.1f"),
    "FD/40": st.column_config.NumberColumn(format="%.1f"),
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
    f"Showing {len(filtered)} of {total_rows} players &middot; "
    f"Scroll horizontally for all {len(filtered.columns)} columns &middot; {selected_date}"
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
