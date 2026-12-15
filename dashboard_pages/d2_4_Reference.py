"""
BYST Agency Dashboard — D2 Reference: system documentation for D2 pipeline.
"""
from __future__ import annotations

import streamlit as st

from components.theme import (
    BG_CARD,
    BORDER,
    BYST,
    BYST_BRIGHT,
    GOLD,
    TEXT,
    TEXT_DIM,
    TEXT_MUTED,
    inject_css,
    page_footer,
    page_header,
    page_title,
    section_header,
)

# ---------------------------------------------------------------------------
# Page chrome
# ---------------------------------------------------------------------------
inject_css()
page_header()
page_title("D2 REFERENCE", "Division II system documentation")

# ---------------------------------------------------------------------------
# Transfer Value Score
# ---------------------------------------------------------------------------
section_header("D2 Transfer Value Score (TVS)")

st.markdown(
    f"""
    <div style="font-size:0.88rem;color:{TEXT_DIM};line-height:1.7;margin-bottom:1.5rem;">
        The D2 TVS is a composite percentile-rank score (0–100) computed across all D2 players.
        Youth weighting naturally boosts younger players toward the top of the rankings
        without filtering out upperclassmen.
    </div>

    <table style="width:100%;border-collapse:collapse;font-size:0.82rem;margin-bottom:2rem;">
        <tr style="border-bottom:1px solid {BYST};text-transform:uppercase;letter-spacing:0.1em;">
            <th style="padding:8px 10px;text-align:left;color:{BYST_BRIGHT};font-size:0.72rem;">Category</th>
            <th style="padding:8px 10px;text-align:center;color:{BYST_BRIGHT};font-size:0.72rem;">Weight</th>
            <th style="padding:8px 10px;text-align:left;color:{BYST_BRIGHT};font-size:0.72rem;">Components</th>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">Production</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">60%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">PPG 25%, RPG 12%, APG 12%, SPG 6%, BPG 5%</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">Efficiency</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">10%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">TS% 10%</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">Shooting</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">10%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">3P% 5%, FT% 5%</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">Size</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">5%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Height (inches) 5%</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">Youth</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">5%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Fr=100, So=75, Jr=50, Sr=25</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">FTA Rate</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">5%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Free Throw Attempt Rate 5%</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">AST/TO</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">5%</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Assist-to-Turnover Ratio 5%</td>
        </tr>
    </table>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Grading Scale
# ---------------------------------------------------------------------------
section_header("Grading Scale")

st.markdown(
    f"""
    <table style="width:50%;border-collapse:collapse;font-size:0.82rem;margin-bottom:2rem;">
        <tr style="border-bottom:1px solid {BYST};text-transform:uppercase;letter-spacing:0.1em;">
            <th style="padding:6px 10px;text-align:center;color:{BYST_BRIGHT};font-size:0.72rem;">Grade</th>
            <th style="padding:6px 10px;text-align:center;color:{BYST_BRIGHT};font-size:0.72rem;">Score Range</th>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:#90ee90;font-weight:700;">A</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">&ge; 85</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:#90ee90;">A-</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">80 – 84.9</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:{GOLD};">B+</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">75 – 79.9</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:{GOLD};">B</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">70 – 74.9</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:{GOLD};">B-</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">65 – 69.9</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:#ff6b6b;">C+</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">60 – 64.9</td></tr>
        <tr style="border-bottom:1px solid {BORDER};"><td style="padding:5px 10px;text-align:center;color:#ff6b6b;">C</td><td style="padding:5px 10px;text-align:center;color:{TEXT_DIM};">&lt; 60</td></tr>
    </table>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Pipeline Schedule
# ---------------------------------------------------------------------------
section_header("D2 Pipeline Schedule")

st.markdown(
    f"""
    <div style="font-size:0.85rem;color:{TEXT_DIM};line-height:1.8;">
        <strong style="color:{BYST_BRIGHT};">Weekly (Mondays 8:00 AM)</strong><br>
        <ol style="color:{TEXT_DIM};margin-top:0.3rem;">
            <li>Download D2 stats from cbbanalytics.com (Selenium)</li>
            <li>Build D2 weekly report (Excel with 2 sheets)</li>
            <li>Validate D2 report (schema, row counts, data ranges)</li>
            <li>Run D2 prospect audit (week-over-week TVS diffs, flags)</li>
            <li>Run D2 data quality checks (cbbanalytics.com, CSV freshness)</li>
            <li>Send D2 weekly email digest</li>
        </ol>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Agent Flag Types
# ---------------------------------------------------------------------------
section_header("D2 Agent Flag Types")

st.markdown(
    f"""
    <table style="width:100%;border-collapse:collapse;font-size:0.82rem;margin-bottom:2rem;">
        <tr style="border-bottom:1px solid {BYST};text-transform:uppercase;letter-spacing:0.1em;">
            <th style="padding:8px 10px;text-align:left;color:{BYST_BRIGHT};font-size:0.72rem;">Flag</th>
            <th style="padding:8px 10px;text-align:center;color:{BYST_BRIGHT};font-size:0.72rem;">Priority</th>
            <th style="padding:8px 10px;text-align:left;color:{BYST_BRIGHT};font-size:0.72rem;">Trigger</th>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">RISING</td>
            <td style="padding:7px 10px;text-align:center;color:#ff6b6b;font-weight:700;">HIGH</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">TVS increase &ge; 8 points week-over-week</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">DROPPING</td>
            <td style="padding:7px 10px;text-align:center;color:#ff6b6b;font-weight:700;">HIGH</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">TVS decrease &le; -8 points week-over-week</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">NEW_ENTRANT</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">MEDIUM</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">New to Top 500 with TVS &ge; 70</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">YOUTH_RISER</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">MEDIUM</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Fr/So in top 100 with TVS &ge; 75</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">LOW_VOLUME</td>
            <td style="padding:7px 10px;text-align:center;color:{GOLD};font-weight:700;">MEDIUM</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">TS% &gt; 58, Usage% &lt; 15, PPG &gt; 6 (hidden gem)</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">EFFICIENCY_FLAG</td>
            <td style="padding:7px 10px;text-align:center;color:{TEXT_DIM};font-weight:700;">LOW</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">PPG &gt; 14 but TS% &lt; 45</td>
        </tr>
        <tr style="border-bottom:1px solid {BORDER};">
            <td style="padding:7px 10px;color:{TEXT};">USAGE</td>
            <td style="padding:7px 10px;text-align:center;color:{TEXT_DIM};font-weight:700;">LOW</td>
            <td style="padding:7px 10px;color:{TEXT_DIM};">Usage% &gt; 25, TS% &lt; 45, PPG &gt; 10</td>
        </tr>
    </table>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Data Source
# ---------------------------------------------------------------------------
section_header("Data Source")

st.markdown(
    f"""
    <div style="font-size:0.85rem;color:{TEXT_DIM};line-height:1.8;">
        D2 player stats are sourced from <strong style="color:{BYST_BRIGHT};">cbbanalytics.com</strong>
        via automated Selenium download. Two stat categories are merged by player ID:
        <ul style="margin-top:0.3rem;">
            <li><strong>Offensive Stats</strong> — Usage%, TS%, shooting splits, assist/turnover metrics</li>
            <li><strong>Traditional Boxscore</strong> — Per-game counting stats (PPG, RPG, APG, etc.)</li>
        </ul>
        Combined output: ~2,500 players across ~300 D2 teams, 64 raw columns.
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
page_footer()
