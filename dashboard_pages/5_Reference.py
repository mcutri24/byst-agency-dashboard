"""
BYST Agency Dashboard — Reference page: system documentation.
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
    page_footer,
    page_header,
    page_title,
    section_header,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
BG_CARD = "#0a0a14"
BORDER = "rgba(123,47,255,0.15)"


def _agent_card(name: str, path: str, schedule: str, description: str) -> str:
    """Build an HTML card describing an agent."""
    return (
        f'<div class="flag-card">'
        f'<div style="font-weight:700; font-size:1rem; color:{BYST_BRIGHT};">{name}</div>'
        f'<div style="font-size:0.72rem; color:{TEXT_DIM}; margin-top:0.15rem;">'
        f"{path} &middot; {schedule}</div>"
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; margin-top:0.5rem; line-height:1.5;">'
        f"{description}</div>"
        f"</div>"
    )


def _table_header(columns: list[str]) -> str:
    """Build a purple-bordered table header row."""
    cells = "".join(
        f'<th style="text-align:left; padding:0.5rem 0.8rem; font-size:9px; '
        f"text-transform:uppercase; letter-spacing:0.12em; color:{BYST_BRIGHT}; "
        f'font-weight:700;">{c}</th>'
        for c in columns
    )
    return (
        f'<tr style="border-bottom:2px solid {BYST};">{cells}</tr>'
    )


def _table_row(cells: list[str]) -> str:
    """Build a standard data row."""
    tds = "".join(
        f'<td style="padding:0.45rem 0.8rem; font-size:0.82rem; color:{TEXT_DIM}; '
        f'border-bottom:1px solid #111118;">{c}</td>'
        for c in cells
    )
    return f"<tr>{tds}</tr>"


def _wrap_table(header_cols: list[str], rows: list[list[str]]) -> str:
    """Wrap header + rows into a full HTML table."""
    header = _table_header(header_cols)
    body = "".join(_table_row(r) for r in rows)
    return (
        f'<table style="width:100%; border-collapse:collapse; margin-top:0.5rem;">'
        f"{header}{body}</table>"
    )


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

def main() -> None:
    inject_css()
    page_header()
    page_title("REFERENCE", "System documentation")

    # -----------------------------------------------------------------------
    # 1. Agents
    # -----------------------------------------------------------------------
    section_header("Agents")

    st.markdown(
        _agent_card(
            "Report Validator",
            "scripts/report_validator.py",
            "After every daily and weekly report",
            "Validates Excel reports. <strong>Daily:</strong> checks file exists, 25 columns, "
            "1\u201325 rows, no dupe player+team, scores 0\u2013150, tiers Low Mid/Low DI, "
            "classes Fr/So. <strong>Weekly:</strong> checks All Players + Prospects tabs, "
            "row counts (3500\u20135500 / 400\u20131500), no dupes, transfer scores 0\u2013100, "
            "conference coverage.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        _agent_card(
            "Prospect Auditor",
            "scripts/prospect_auditor.py",
            "Daily (accumulate) + Weekly (audit)",
            "Core intelligence agent. <strong>Daily:</strong> reads daily Excel, accumulates "
            "appearances, scores, game impacts, and trends in daily_accumulator.json. "
            "<strong>Weekly:</strong> cross-reference audit comparing daily standouts vs weekly "
            "rankings, generates flags (RISING, DROPPING, BREAKOUT, LOW_VOLUME, USAGE, "
            "EFFICIENCY_FLAG), writes Flag column directly into the weekly Excel Prospects "
            "tab (color-coded by priority), computes WoW changes, archives to audit_history.json.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        _agent_card(
            "Data Quality Monitor",
            "scripts/data_quality_monitor.py",
            "After every daily report",
            "ESPN API reachability, game count sanity (5\u201380/day Nov\u2013Mar), roster match "
            "rate (alert &lt;85%), team map staleness (warn &gt;90 days). Warnings don\u2019t "
            "block pipeline.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        _agent_card(
            "Email Digest",
            "scripts/email_digest.py",
            "After daily + weekly pipelines",
            "Gmail SMTP emails with Excel attachments. <strong>Daily:</strong> top performers "
            "Excel + brief summary. <strong>Weekly:</strong> prospects Excel (includes Flag column "
            "from audit) + count + flag summary. Recipients via AGENCY_EMAILS in .env.",
        ),
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # 2. Flag Types
    # -----------------------------------------------------------------------
    section_header("Flag Types")

    flag_rows = [
        [
            f'<span style="font-weight:700;">RISING</span>',
            f'<span style="color:{RED};">HIGH</span>',
            "TVS increased &ge; 8 points week-over-week",
        ],
        [
            f'<span style="font-weight:700;">DROPPING</span>',
            f'<span style="color:{RED};">HIGH</span>',
            "TVS decreased &ge; 8 points week-over-week",
        ],
        [
            f'<span style="font-weight:700;">BREAKOUT</span>',
            f'<span style="color:{GOLD};">MEDIUM</span>',
            "Game Impact &ge; 1.5x Season Impact AND &ge; 20. "
            "Impact = PTS + REB&times;1.2 + AST&times;1.5 + STL&times;2 + BLK&times;2",
        ],
        [
            f'<span style="font-weight:700;">LOW_VOLUME</span>',
            f'<span style="color:{GOLD};">MEDIUM</span>',
            "eFG% &gt; 55% and Usage% &lt; 15% and PPG &gt; 5 — very efficient but underutilized, hidden gem with breakout potential",
        ],
        [
            f'<span style="font-weight:700;">USAGE</span>',
            f'<span style="color:rgba(255,255,255,0.35);">LOW</span>',
            "Usage% &gt; 25% and eFG% &lt; 40% and PPG &gt; 10 — high usage but inefficient, production may be volume-driven",
        ],
        [
            f'<span style="font-weight:700;">EFFICIENCY_FLAG</span>',
            f'<span style="color:rgba(255,255,255,0.35);">LOW</span>',
            "PPG &gt; 12 but eFG% &lt; 40% — high volume, low efficiency",
        ],
    ]

    st.markdown(
        _wrap_table(["Flag", "Priority", "Trigger"], flag_rows),
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # 3. Daily Performance Scoring
    # -----------------------------------------------------------------------
    section_header("Daily Performance Scoring")

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; font-weight:600; '
        f'margin-bottom:0.4rem;">Base Score</div>'
        f'<div style="background:{BG_CARD}; border:1px solid {BORDER}; border-radius:6px; '
        f'padding:0.7rem 1rem; font-family:monospace; font-size:0.82rem; color:{BYST_BRIGHT};">'
        f"score = (PTS &times; 1.0) + (REB &times; 1.2) + (AST &times; 1.5) + "
        f"(STL &times; 2.0) + (BLK &times; 2.0) + (3PM &times; 0.5)</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; font-weight:600; '
        f'margin-top:1rem; margin-bottom:0.4rem;">Efficiency Modifiers</div>',
        unsafe_allow_html=True,
    )
    eff_rows = [
        [
            "FGA &ge; 10 &amp; FG% &ge; 60%",
            f'<span style="color:{GREEN};">1.10x</span>',
        ],
        [
            "FGA &ge; 10 &amp; FG% &ge; 50%",
            f'<span style="color:{GREEN};">1.05x</span>',
        ],
        [
            "FGA &ge; 12 &amp; FG% &lt; 30%",
            f'<span style="color:{RED};">0.85x</span>',
        ],
    ]
    st.markdown(
        _wrap_table(["Condition", "Modifier"], eff_rows),
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; font-weight:600; '
        f'margin-top:1rem; margin-bottom:0.4rem;">Opponent Tier Boost</div>',
        unsafe_allow_html=True,
    )
    tier_rows = [
        [
            "High DI",
            f'<span style="color:{GREEN};">1.25x</span>',
        ],
        [
            "Strong Mid",
            f'<span style="color:{GREEN};">1.10x</span>',
        ],
        [
            "Low Mid",
            f'<span style="color:{TEXT_DIM};">1.00x</span>',
        ],
        [
            "Low DI",
            f'<span style="color:{RED};">0.95x</span>',
        ],
    ]
    st.markdown(
        _wrap_table(["Opponent Tier", "Multiplier"], tier_rows),
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div style="font-size:0.78rem; color:{TEXT_MUTED}; margin-top:0.6rem; '
        f'font-style:italic;">Thresholds: MIN &ge; 10, Score &ge; 10</div>',
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # 4. Transfer Value Score (TVS)
    # -----------------------------------------------------------------------
    section_header("Transfer Value Score (TVS)")

    tvs_rows = [
        [
            "Production",
            f'<span style="font-weight:700; color:{BYST_BRIGHT};">60%</span>',
        ],
        ["Efficiency", "10%"],
        ["Shooting", "10%"],
        ["Size", "10%"],
        ["Youth", "5%"],
        ["SOS", "5%"],
    ]
    st.markdown(
        _wrap_table(["Component", "Weight"], tvs_rows),
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # 5. Conference Tiers
    # -----------------------------------------------------------------------
    section_header("Conference Tiers")

    conf_rows = [
        [
            f'<span style="color:{GOLD}; font-weight:700;">High DI</span>',
            "ACC, B10, B12, SEC, BE, P12",
        ],
        [
            f'<span style="color:{GREEN}; font-weight:700;">Strong Mid</span>',
            "A10, WCC, MWC, Amer, MVC",
        ],
        [
            f'<span style="color:{BYST_BRIGHT}; font-weight:700;">Low Mid</span>',
            "CAA, CUSA, MAC, SB, ASun, Horz, BSky, WAC, UAC, BW, SC, Sum, OVC, Slnd, Ivy",
        ],
        [
            f'<span style="color:{TEXT_DIM}; font-weight:700;">Low DI</span>',
            "MAAC, MC, NEC, PL, MEAC, SWAC, AE, BSth",
        ],
    ]
    st.markdown(
        _wrap_table(["Tier", "Conferences"], conf_rows),
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # 6. Pipeline Schedule
    # -----------------------------------------------------------------------
    section_header("Pipeline Schedule")

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; font-weight:600; '
        f'margin-bottom:0.4rem;">Daily Pipeline</div>',
        unsafe_allow_html=True,
    )

    daily_steps = [
        "daily_top_performers.py",
        "report_validator.py --daily",
        "prospect_auditor.py --daily",
        "data_quality_monitor.py",
        "email_digest.py --daily",
        "sync_dashboard.bat",
    ]
    daily_html = "".join(
        f'<div style="padding:0.35rem 0; font-size:0.82rem; color:{TEXT_DIM}; '
        f'border-bottom:1px solid #111118;">'
        f'<span style="color:{BYST_BRIGHT}; font-weight:700; margin-right:0.5rem;">{i}.</span>'
        f'<span style="font-family:monospace;">{step}</span></div>'
        for i, step in enumerate(daily_steps, 1)
    )
    st.markdown(daily_html, unsafe_allow_html=True)

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TEXT_DIM}; font-weight:600; '
        f'margin-top:1rem; margin-bottom:0.4rem;">Weekly Pipeline</div>',
        unsafe_allow_html=True,
    )

    weekly_steps = [
        "weekly_di_stats_report.py",
        "report_validator.py --weekly",
        "prospect_auditor.py --weekly",
        "email_digest.py --weekly",
        "sync_dashboard.bat",
    ]
    weekly_html = "".join(
        f'<div style="padding:0.35rem 0; font-size:0.82rem; color:{TEXT_DIM}; '
        f'border-bottom:1px solid #111118;">'
        f'<span style="color:{BYST_BRIGHT}; font-weight:700; margin-right:0.5rem;">{i}.</span>'
        f'<span style="font-family:monospace;">{step}</span></div>'
        for i, step in enumerate(weekly_steps, 1)
    )
    st.markdown(weekly_html, unsafe_allow_html=True)

    st.markdown(
        f'<div style="font-size:0.78rem; color:{TEXT_MUTED}; margin-top:0.6rem; '
        f'font-style:italic;">Both run at 8:00 AM via Windows Task Scheduler '
        f"(StartWhenAvailable enabled)</div>",
        unsafe_allow_html=True,
    )

    page_footer()


main()
