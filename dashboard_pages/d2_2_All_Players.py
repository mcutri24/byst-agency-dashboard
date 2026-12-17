"""
BYST Agency Dashboard — D2 All Players: weekly D2 database.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from components.theme import (
    EXCEL_GREEN_BG,
    EXCEL_GREEN_FG,
    EXCEL_LIGHT_GREEN_BG,
    EXCEL_YELLOW_BG,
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
    list_d2_weekly_reports,
    load_d2_weekly_all_players,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("D2 ALL PLAYERS", "Weekly Division II database")

# ---------------------------------------------------------------------------
# Data source
# ---------------------------------------------------------------------------
reports = list_d2_weekly_reports()

if not reports:
    st.info("No D2 weekly stat reports found.")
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
df = load_d2_weekly_all_players(path, _get_mtime(path))

if df.empty:
    st.warning(f"Report for {selected_date} is empty.")
    page_footer()
    st.stop()

total_rows = len(df)

# ── Compute Eval Boxes: count of 5 efficiency thresholds met ──
if all(c in df.columns for c in ["2P%", "3P%", "FTA Rate", "FT%", "AST/TOV"]):
    df.insert(
        0,
        "Eval Boxes",
        (df["2P%"] >= 44).astype(int)
        + (df["3P%"] >= 37).astype(int)
        + (df["FTA Rate"] >= 25).astype(int)
        + (df["FT%"] >= 75).astype(int)
        + (df["AST/TOV"] >= 1.5).astype(int),
    )

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
c1, c2, c3 = st.columns(3)

with c1:
    search_player = st.text_input("Search Player", "")

with c2:
    if "Class" in df.columns:
        classes = ["All"] + sorted(df["Class"].dropna().unique().tolist())
    else:
        classes = ["All"]
    sel_class = st.selectbox("Class", classes, index=0)

with c3:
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
if sel_class != "All" and "Class" in filtered.columns:
    filtered = filtered[filtered["Class"] == sel_class]
if sel_pos != "All" and "Pos" in filtered.columns:
    filtered = filtered[filtered["Pos"] == sel_pos]

# ---------------------------------------------------------------------------
# Display column ordering — match D2 Excel sheet
# ---------------------------------------------------------------------------
display_order = [
    "Eval Boxes", "Player", "Pos", "Ht", "Class", "Team",
    "GP", "GS", "MPG",
    "PPG", "RPG", "APG", "SPG", "BPG", "TOPG",
    "AST/TOV", "TS%", "2P%", "3P%", "FT%", "FTA Rate", "3PAr", "Usage%",
]
display_cols = [c for c in display_order if c in filtered.columns]
for c in filtered.columns:
    if c not in display_cols:
        display_cols.append(c)

filtered = filtered[display_cols]

section_header(f"D2 All Players — {selected_date}")

# ---------------------------------------------------------------------------
# Conditional formatting via Pandas Styler
# ---------------------------------------------------------------------------


def _style_ppg(val):
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 18:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if v >= 14:
        return f"background-color: {EXCEL_LIGHT_GREEN_BG}; color: #333"
    return ""


def _style_usage(val):
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 25:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    return ""


def _style_eval_boxes(val):
    try:
        v = int(val)
    except (ValueError, TypeError):
        return ""
    if v >= 4:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if v >= 3:
        return f"background-color: {EXCEL_YELLOW_BG}; color: #333"
    return ""


styled = filtered.style
if "Eval Boxes" in filtered.columns:
    styled = styled.map(_style_eval_boxes, subset=["Eval Boxes"])
if "PPG" in filtered.columns:
    styled = styled.map(_style_ppg, subset=["PPG"])
if "Usage%" in filtered.columns:
    styled = styled.map(_style_usage, subset=["Usage%"])

# ---------------------------------------------------------------------------
# Column config — match D2 Excel number formats
# ---------------------------------------------------------------------------
col_cfg: dict = {
    "Eval Boxes": st.column_config.NumberColumn(format="%d"),
    "GP": st.column_config.NumberColumn(format="%d"),
    "GS": st.column_config.NumberColumn(format="%d"),
    "MPG": st.column_config.NumberColumn(format="%.1f"),
    "PPG": st.column_config.NumberColumn(format="%.1f"),
    "RPG": st.column_config.NumberColumn(format="%.1f"),
    "APG": st.column_config.NumberColumn(format="%.1f"),
    "SPG": st.column_config.NumberColumn(format="%.1f"),
    "BPG": st.column_config.NumberColumn(format="%.1f"),
    "TOPG": st.column_config.NumberColumn(format="%.1f"),
    "AST/TOV": st.column_config.NumberColumn(format="%.2f"),
    "TS%": st.column_config.NumberColumn(format="%.1f%%"),
    "2P%": st.column_config.NumberColumn(format="%.1f%%"),
    "3P%": st.column_config.NumberColumn(format="%.1f%%"),
    "FT%": st.column_config.NumberColumn(format="%.1f%%"),
    "FTA Rate": st.column_config.NumberColumn(format="%.1f%%"),
    "3PAr": st.column_config.NumberColumn(format="%.1f%%"),
    "Usage%": st.column_config.NumberColumn(format="%.1f%%"),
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

st.markdown(
    f'<div style="color:{TEXT_MUTED};font-size:0.75rem;margin-top:0.5rem;">'
    f"Showing {len(filtered)} of {total_rows} D2 players &middot; "
    f"Scroll horizontally for all {len(filtered.columns)} columns &middot; {selected_date}"
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
