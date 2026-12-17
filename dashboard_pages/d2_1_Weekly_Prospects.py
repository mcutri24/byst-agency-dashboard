"""
BYST Agency Dashboard — D2 Weekly Prospects: transfer value rankings.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from components.theme import (
    BYST_BRIGHT,
    EXCEL_GREEN_BG,
    EXCEL_GREEN_FG,
    EXCEL_LIGHT_GREEN_BG,
    EXCEL_RED_BG,
    EXCEL_YELLOW_BG,
    GOLD,
    RED,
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
    load_d2_weekly_prospects,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("D2 WEEKLY PROSPECTS", "Division II transfer value rankings")

# ---------------------------------------------------------------------------
# Data source
# ---------------------------------------------------------------------------
reports = list_d2_weekly_reports()

if not reports:
    st.info("No D2 weekly prospect reports found.")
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
selected_date = st.selectbox("Snapshot Week", dates, index=0)
path = date_map[selected_date]
df = load_d2_weekly_prospects(path, _get_mtime(path))

if df.empty:
    st.warning(f"Prospects sheet for {selected_date} is empty.")
    page_footer()
    st.stop()

total_rows = len(df)

# ---------------------------------------------------------------------------
# Week-over-week change
# ---------------------------------------------------------------------------
selected_idx = dates.index(selected_date)
if selected_idx + 1 < len(dates):
    prev_date = dates[selected_idx + 1]
    prev_path = date_map[prev_date]
    prev_df = load_d2_weekly_prospects(prev_path, _get_mtime(prev_path))

    if not prev_df.empty:
        join_cols = ["Player", "Team"]
        if all(c in df.columns for c in join_cols) and all(
            c in prev_df.columns for c in join_cols
        ):
            prev_sub = prev_df[join_cols + ["Score", "Rank"]].copy()
            prev_sub = prev_sub.rename(
                columns={"Score": "prev_Score", "Rank": "prev_Rank"}
            )
            df = df.merge(prev_sub, on=join_cols, how="left")

            df["WoW TVS"] = df["Score"] - df["prev_Score"]
            df["WoW Rank"] = df["prev_Rank"] - df["Rank"]

            df = df.drop(columns=["prev_Score", "prev_Rank"])

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
has_class = "Class" in df.columns
has_pos = "Pos" in df.columns

num_filters = sum([has_class, has_pos, True])  # TVS slider always present
cols = st.columns(num_filters)
idx = 0

if has_class:
    with cols[idx]:
        classes = ["All"] + sorted(df["Class"].dropna().unique().tolist())
        sel_class = st.selectbox("Class", classes, index=0)
    idx += 1
else:
    sel_class = "All"

if has_pos:
    with cols[idx]:
        positions = ["All"] + sorted(df["Pos"].dropna().unique().tolist())
        sel_pos = st.selectbox("Position", positions, index=0)
    idx += 1
else:
    sel_pos = "All"

with cols[idx]:
    min_tvs = st.slider("Min TVS", 0, 100, 0, step=5)

# Apply filters
filtered = df.copy()
if sel_class != "All" and "Class" in filtered.columns:
    filtered = filtered[filtered["Class"] == sel_class]
if sel_pos != "All" and "Pos" in filtered.columns:
    filtered = filtered[filtered["Pos"] == sel_pos]
if min_tvs > 0 and "Score" in filtered.columns:
    filtered = filtered[filtered["Score"] >= min_tvs]

# ---------------------------------------------------------------------------
# Display column ordering — match D2 Excel Prospects sheet
# ---------------------------------------------------------------------------
display_order = [
    "Rank", "Score", "Grade", "Eval Boxes",
    "Player", "Pos", "Ht", "Class", "Team",
    "GP", "GS", "MPG",
    "PPG", "RPG", "APG", "SPG", "BPG", "TOPG",
    "AST/TOV", "TS%", "2P%", "3P%", "FT%", "FTA Rate", "3PAr", "Usage%",
    "WoW TVS", "WoW Rank",
]
display_cols = [c for c in display_order if c in filtered.columns]
for c in filtered.columns:
    if c not in display_cols:
        display_cols.append(c)

filtered = filtered[display_cols]

section_header(f"D2 Prospect Rankings — {selected_date}")

# ---------------------------------------------------------------------------
# Conditional formatting via Pandas Styler
# ---------------------------------------------------------------------------


def _style_score(val):
    try:
        v = float(val)
    except (ValueError, TypeError):
        return ""
    if v >= 80:
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if v >= 65:
        return f"background-color: {EXCEL_YELLOW_BG}; color: #333"
    return f"background-color: {EXCEL_RED_BG}; color: #333"


def _style_grade(val):
    s = str(val).strip()
    if s.startswith("A"):
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if s.startswith("B"):
        return f"background-color: {EXCEL_YELLOW_BG}; color: #333"
    if s and s != "nan":
        return f"background-color: {EXCEL_RED_BG}; color: #333"
    return ""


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


# Apply conditional formatting
styled = filtered.style
if "Score" in filtered.columns:
    styled = styled.map(_style_score, subset=["Score"])
if "Grade" in filtered.columns:
    styled = styled.map(_style_grade, subset=["Grade"])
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
    "Rank": st.column_config.NumberColumn(format="%d"),
    "Score": st.column_config.NumberColumn(format="%.1f"),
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

if "WoW TVS" in filtered.columns:
    col_cfg["WoW TVS"] = st.column_config.NumberColumn(format="%+.1f")
if "WoW Rank" in filtered.columns:
    col_cfg["WoW Rank"] = st.column_config.NumberColumn(format="%+d")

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
    f"Showing {len(filtered)} of {total_rows} D2 prospects &middot; "
    f"Scroll horizontally for all {len(filtered.columns)} columns &middot; {selected_date}"
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
