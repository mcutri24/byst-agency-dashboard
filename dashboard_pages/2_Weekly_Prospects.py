"""
BYST Agency Dashboard — Weekly Prospects: transfer value rankings (from Excel).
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
    list_weekly_reports,
    load_weekly_prospects_excel,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("WEEKLY PROSPECTS", "Transfer value rankings")

# ---------------------------------------------------------------------------
# Data source — load from Excel Prospects sheet (not JSON snapshots)
# ---------------------------------------------------------------------------
reports = list_weekly_reports()

if not reports:
    st.info("No weekly prospect reports found.")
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
df = load_weekly_prospects_excel(path, _get_mtime(path))

if df.empty:
    st.warning(f"Prospects sheet for {selected_date} is empty.")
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
        # Only convert if values are in 0-1 range (guard against double-conversion)
        if df[col].dropna().max() <= 1.5:
            df[col] = df[col] * 100

# ---------------------------------------------------------------------------
# Week-over-week change
# ---------------------------------------------------------------------------
selected_idx = dates.index(selected_date)
if selected_idx + 1 < len(dates):
    prev_date = dates[selected_idx + 1]
    prev_path = date_map[prev_date]
    prev_df = load_weekly_prospects_excel(prev_path, _get_mtime(prev_path))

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
            # Positive rank change = improved (lower rank number is better)
            df["WoW Rank"] = df["prev_Rank"] - df["Rank"]

            df = df.drop(columns=["prev_Score", "prev_Rank"])

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
has_conf = "Conf" in df.columns
has_class = "Class" in df.columns
has_pos = "Pos" in df.columns
has_tier = "Tier" in df.columns
has_flag = "Flag" in df.columns and df["Flag"].fillna("").str.strip().ne("").any()

num_filters = sum([has_conf, has_class, has_pos, has_tier, has_flag, True])  # TVS slider
cols = st.columns(num_filters)
idx = 0

if has_conf:
    with cols[idx]:
        confs = ["All"] + sorted(df["Conf"].dropna().unique().tolist())
        sel_conf = st.selectbox("Conference", confs, index=0)
    idx += 1
else:
    sel_conf = "All"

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

if has_tier:
    with cols[idx]:
        tiers = ["All"] + sorted(df["Tier"].dropna().unique().tolist())
        sel_tier = st.selectbox("Tier", tiers, index=0)
    idx += 1
else:
    sel_tier = "All"

if has_flag:
    with cols[idx]:
        # Build unique flag types from comma-separated values
        all_flags = set()
        for val in df["Flag"].dropna():
            for f in str(val).split(","):
                f = f.strip()
                if f:
                    all_flags.add(f)
        flag_opts = ["All", "Flagged Only"] + sorted(all_flags)
        sel_flag = st.selectbox("Flag", flag_opts, index=0)
    idx += 1
else:
    sel_flag = "All"

with cols[idx]:
    min_tvs = st.slider("Min TVS", 0, 100, 0, step=5)

# Apply filters
filtered = df.copy()
if sel_conf != "All" and "Conf" in filtered.columns:
    filtered = filtered[filtered["Conf"] == sel_conf]
if sel_class != "All" and "Class" in filtered.columns:
    filtered = filtered[filtered["Class"] == sel_class]
if sel_pos != "All" and "Pos" in filtered.columns:
    filtered = filtered[filtered["Pos"] == sel_pos]
if sel_tier != "All" and "Tier" in filtered.columns:
    filtered = filtered[filtered["Tier"] == sel_tier]
if sel_flag == "Flagged Only" and "Flag" in filtered.columns:
    filtered = filtered[filtered["Flag"].fillna("").str.strip().ne("")]
elif sel_flag not in ("All", "Flagged Only") and "Flag" in filtered.columns:
    filtered = filtered[filtered["Flag"].fillna("").str.contains(sel_flag, na=False)]
if min_tvs > 0 and "Score" in filtered.columns:
    filtered = filtered[filtered["Score"] >= min_tvs]

# ---------------------------------------------------------------------------
# Display column ordering — match Excel Prospects sheet
# ---------------------------------------------------------------------------
display_order = [
    "Rank", "Score", "Grade", "Flag",
    "Player", "Pos", "Ht", "Wt", "Class", "Team", "Conf", "Tier",
    "Record", "GP", "GS", "Min%", "MPG",
    "PPG", "RPG", "APG", "SPG", "BPG", "3PM PG", "FTM PG",
    "eFG%", "TS%", "FT%", "2PT%", "3PT%", "Usage%", "Shot%", "FT Rate",
    "ORtg", "Ast Rate", "TO Rate", "OR%", "DR%", "Blk%", "Stl%",
    "FC/40", "FD/40",
    "WoW TVS", "WoW Rank",
]
display_cols = [c for c in display_order if c in filtered.columns]
# Append any remaining columns not in display_order
for c in filtered.columns:
    if c not in display_cols:
        display_cols.append(c)

filtered = filtered[display_cols]

section_header(f"Prospect Rankings — {selected_date}")

# ---------------------------------------------------------------------------
# Conditional formatting via Pandas Styler
# ---------------------------------------------------------------------------


def _style_score(val):
    """Transfer Score color: green >= 80, yellow >= 65, red < 65."""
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
    """Grade color: A=green, B=yellow, C/other=red."""
    s = str(val).strip()
    if s.startswith("A"):
        return f"background-color: {EXCEL_GREEN_BG}; color: {EXCEL_GREEN_FG}"
    if s.startswith("B"):
        return f"background-color: {EXCEL_YELLOW_BG}; color: #333"
    if s and s != "nan":
        return f"background-color: {EXCEL_RED_BG}; color: #333"
    return ""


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


def _style_flag(val):
    """Flag column: color by priority."""
    s = str(val).strip() if pd.notna(val) else ""
    if not s:
        return ""
    high = {"RISING", "DROPPING"}
    medium = {"BREAKOUT", "LOW_VOLUME"}
    flags = {f.strip() for f in s.split(",")}
    if flags & high:
        return f"background-color: {RED}; color: #000; font-weight: bold"
    if flags & medium:
        return f"background-color: {GOLD}; color: #000; font-weight: bold"
    return f"background-color: {BYST_BRIGHT}; color: #000; font-weight: bold"


# Apply conditional formatting
styled = filtered.style
if "Score" in filtered.columns:
    styled = styled.map(_style_score, subset=["Score"])
if "Grade" in filtered.columns:
    styled = styled.map(_style_grade, subset=["Grade"])
if "PPG" in filtered.columns:
    styled = styled.map(_style_ppg, subset=["PPG"])
if "eFG%" in filtered.columns:
    styled = styled.map(_style_efg, subset=["eFG%"])
if "Usage%" in filtered.columns:
    styled = styled.map(_style_usage, subset=["Usage%"])
if "Flag" in filtered.columns:
    styled = styled.map(_style_flag, subset=["Flag"])

# ---------------------------------------------------------------------------
# Column config — match Excel number formats
# ---------------------------------------------------------------------------
col_cfg: dict = {
    "Rank": st.column_config.NumberColumn(format="%d"),
    "Score": st.column_config.NumberColumn(format="%.1f"),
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

# WoW columns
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

# Footer info
st.markdown(
    f'<div style="color:{TEXT_MUTED};font-size:0.75rem;margin-top:0.5rem;">'
    f"Showing {len(filtered)} of {total_rows} prospects &middot; "
    f"Scroll horizontally for all {len(filtered.columns)} columns &middot; {selected_date}"
    f"</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
