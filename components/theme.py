"""
BYST Agency Dashboard — Brand theme, CSS injection, and UI helpers.
"""
import streamlit as st

# ---------------------------------------------------------------------------
# Brand tokens
# ---------------------------------------------------------------------------
BYST = "#7B2FFF"
BYST_BRIGHT = "#A78BFA"
BYST_DARK = "#4C1D95"
BG = "#000000"
BG_CARD = "#0a0a14"
TEXT = "#ededf2"
TEXT_DIM = "rgba(255,255,255,0.55)"
TEXT_MUTED = "rgba(255,255,255,0.22)"
BORDER = "rgba(123,47,255,0.15)"
BORDER_STRONG = "rgba(123,47,255,0.30)"
GOLD = "#FFD700"
GREEN = "#90ee90"
RED = "#ff6b6b"

# Excel conditional formatting colors
EXCEL_GREEN_BG = "#C6EFCE"
EXCEL_GREEN_FG = "#006100"
EXCEL_LIGHT_GREEN_BG = "#E2EFDA"
EXCEL_YELLOW_BG = "#FFF2CC"
EXCEL_RED_BG = "#FFC7CE"

# Excel header group colors
EXCEL_GOLD = "#8B6914"
EXCEL_NAVY = "#1B2A4A"
EXCEL_FOREST = "#1A5632"
EXCEL_STEEL = "#3D5A80"
EXCEL_TEAL = "#1A4A4A"

TIER_COLORS: dict[str, str] = {
    "Elite":    "#FFD700",
    "Tier 1":   "#A78BFA",
    "Tier 2":   "#7B2FFF",
    "Tier 3":   "#38bdf8",
    "Tier 4":   "#90ee90",
    "Watchlist": "rgba(255,255,255,0.55)",
}

PRIORITY_COLORS: dict[str, str] = {
    "HIGH":   "#ff6b6b",
    "MEDIUM": "#FFD700",
    "LOW":    "#90ee90",
}

# ---------------------------------------------------------------------------
# CSS injection
# ---------------------------------------------------------------------------

def inject_css() -> None:
    """Inject BYST brand CSS into the current Streamlit page."""
    st.markdown(
        f"""
        <style>
        /* ---- Hide default Streamlit chrome (keep sidebar + nav visible) ---- */
        /* NOTE: #MainMenu hides the sidebar nav in Streamlit 1.68 — do not use */
        footer {{visibility: hidden;}}
        [data-testid="stToolbar"] {{visibility: hidden;}}
        .stDeployButton {{visibility: hidden;}}

        /* ---- Global background ---- */
        .stApp {{
            background-color: {BG};
            color: {TEXT};
        }}

        /* ---- Sidebar ---- */
        section[data-testid="stSidebar"] {{
            background-color: {BG_CARD};
        }}
        section[data-testid="stSidebar"] .stMarkdown {{
            color: {TEXT};
        }}

        /* ---- Purple frame border on main content ---- */
        .main .block-container {{
            border: 1px solid {BORDER};
            border-radius: 8px;
            padding: 2rem 2.5rem;
        }}

        /* ---- Typography ---- */
        h1, h2, h3, h4, h5, h6 {{
            color: {TEXT} !important;
            font-family: 'Inter', sans-serif;
        }}
        p, span, li, div {{
            color: {TEXT};
        }}

        /* ---- Metric cards ---- */
        .metric-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 1.1rem 1.3rem;
            text-align: center;
        }}
        .metric-card .metric-value {{
            font-size: 2rem;
            font-weight: 800;
            color: {BYST_BRIGHT};
            line-height: 1.1;
        }}
        .metric-card .metric-label {{
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: {TEXT_DIM};
            margin-top: 0.25rem;
        }}
        .metric-card .metric-detail {{
            font-size: 0.68rem;
            color: {TEXT_MUTED};
            margin-top: 0.15rem;
        }}

        /* ---- Status dots ---- */
        .status-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            margin-right: 6px;
            vertical-align: middle;
        }}
        .status-dot.green  {{ background: {GREEN}; }}
        .status-dot.red    {{ background: {RED}; }}
        .status-dot.gold   {{ background: {GOLD}; }}
        .status-dot.purple {{ background: {BYST}; }}

        /* ---- Activity badges ---- */
        .activity-badge {{
            display: inline-block;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }}
        .activity-badge.high   {{ background: rgba(255,107,107,0.18); color: {RED}; }}
        .activity-badge.medium {{ background: rgba(255,215,0,0.15);   color: {GOLD}; }}
        .activity-badge.low    {{ background: rgba(144,238,144,0.15); color: {GREEN}; }}

        /* ---- Flag cards ---- */
        .flag-card {{
            background: {BG_CARD};
            border-left: 3px solid {BYST};
            border-radius: 6px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.6rem;
        }}
        .flag-card.high   {{ border-left-color: {RED}; }}
        .flag-card.medium {{ border-left-color: {GOLD}; }}
        .flag-card.low    {{ border-left-color: {GREEN}; }}

        /* ---- Section headers ---- */
        .section-header {{
            color: {BYST_BRIGHT};
            font-size: 0.82rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.18em;
            border-bottom: 1px solid {BORDER};
            padding-bottom: 0.4rem;
            margin-top: 2rem;
            margin-bottom: 1rem;
        }}

        /* ---- Footer ---- */
        .byst-footer {{
            text-align: center;
            color: {TEXT_MUTED};
            font-size: 0.7rem;
            letter-spacing: 0.08em;
            padding: 2rem 0 1rem 0;
            border-top: 1px solid {BORDER};
            margin-top: 3rem;
        }}

        /* ---- Selectbox / input label styling ---- */
        .stSelectbox label,
        .stTextInput label,
        .stNumberInput label,
        .stDateInput label,
        .stMultiSelect label {{
            text-transform: uppercase;
            letter-spacing: 0.10em;
            font-size: 0.75rem;
            font-weight: 600;
            color: {TEXT_DIM} !important;
        }}

        /* ---- Filter inputs — ensure text visibility on dark bg ---- */
        .stTextInput input {{
            color: {TEXT} !important;
        }}

        /* ---- Tracked headers (all uppercase with letter-spacing) ---- */
        .tracked {{
            text-transform: uppercase;
            letter-spacing: 0.14em;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# UI helper components
# ---------------------------------------------------------------------------

def page_header() -> None:
    """Render the top header bar: BYST MGMT left, THE BLUEPRINT right."""
    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; align-items:center;
                    padding:0.6rem 0; margin-bottom:0.5rem;
                    border-bottom:1px solid {BORDER};">
            <span style="font-weight:800; font-size:1rem; letter-spacing:0.18em;
                         color:{BYST_BRIGHT}; text-transform:uppercase;">
                BYST MGMT
            </span>
            <span style="font-weight:600; font-size:0.72rem; letter-spacing:0.22em;
                         color:{TEXT_DIM}; text-transform:uppercase;">
                THE BLUEPRINT
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_title(title: str, subtitle: str = "") -> None:
    """Render a large bold italic purple title with an optional small tracked subtitle."""
    sub_html = ""
    if subtitle:
        sub_html = (
            f'<div style="font-size:0.72rem; text-transform:uppercase; '
            f'letter-spacing:0.18em; color:{TEXT_DIM}; margin-top:0.3rem;">'
            f"{subtitle}</div>"
        )
    st.markdown(
        f"""
        <div style="margin-bottom:1.5rem;">
            <div style="font-size:2.2rem; font-weight:800; font-style:italic;
                        color:{BYST}; line-height:1.15;">
                {title}
            </div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_footer() -> None:
    """Render the standard page footer."""
    st.markdown(
        '<div class="byst-footer">BYST Management Analytics &middot; Automated Dashboard</div>',
        unsafe_allow_html=True,
    )


def metric_card(value: str, label: str, detail: str = "") -> str:
    """Return an HTML string for a metric card (caller wraps in st.markdown)."""
    detail_html = ""
    if detail:
        detail_html = f'<div class="metric-detail">{detail}</div>'
    return (
        f'<div class="metric-card">'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-label">{label}</div>'
        f"{detail_html}"
        f"</div>"
    )


def section_header(text: str) -> None:
    """Render a section divider with purple tracked text."""
    st.markdown(
        f'<div class="section-header">{text}</div>',
        unsafe_allow_html=True,
    )
