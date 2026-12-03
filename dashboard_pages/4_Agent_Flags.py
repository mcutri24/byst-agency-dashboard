"""
BYST Agency Dashboard — Agent Flags page: audit intelligence viewer.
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
    load_audit,
)

# ---------------------------------------------------------------------------
# Priority badge styling
# ---------------------------------------------------------------------------
PRIORITY_STYLES: dict[str, dict[str, str]] = {
    "HIGH": {
        "bg": "rgba(255,107,107,0.15)",
        "color": "#ff6b6b",
        "border": "rgba(255,107,107,0.3)",
    },
    "MEDIUM": {
        "bg": "rgba(255,215,0,0.1)",
        "color": "#FFD700",
        "border": "rgba(255,215,0,0.2)",
    },
    "LOW": {
        "bg": "rgba(255,255,255,0.05)",
        "color": "rgba(255,255,255,0.35)",
        "border": "rgba(255,255,255,0.1)",
    },
}

PRIORITY_CARD_COLORS: dict[str, str] = {
    "HIGH": RED,
    "MEDIUM": GOLD,
    "LOW": "rgba(255,255,255,0.35)",
}


def _flag_card_html(flag: dict) -> str:
    """Build HTML for a single flag card."""
    priority = flag.get("priority", "LOW").upper()
    ps = PRIORITY_STYLES.get(priority, PRIORITY_STYLES["LOW"])
    card_class = priority.lower()

    # Priority badge
    badge = (
        f'<span class="flag-priority" style="display:inline-block; padding:0.15rem 0.55rem; '
        f"border-radius:999px; font-size:0.68rem; font-weight:700; text-transform:uppercase; "
        f"letter-spacing:0.06em; background:{ps['bg']}; color:{ps['color']}; "
        f"border:1px solid {ps['border']}; margin-right:0.5rem;\">"
        f"{priority}</span>"
    )

    # Flag type
    flag_type = flag.get("type", "UNKNOWN")
    type_label = (
        f'<span class="flag-type" style="font-size:0.72rem; font-weight:600; '
        f'color:{TEXT_DIM}; text-transform:uppercase; letter-spacing:0.08em;">'
        f"{flag_type}</span>"
    )

    # Player + team
    player = flag.get("player", "Unknown")
    team = flag.get("team", "")
    team_part = f' <span style="color:{TEXT_DIM}; font-size:0.82rem;">&middot; {team}</span>' if team else ""
    player_line = (
        f'<div class="flag-player" style="margin-top:0.4rem;">'
        f'<span style="font-weight:700; font-size:15px;">{player}</span>{team_part}</div>'
    )

    # Detail
    detail = flag.get("detail", "")
    detail_line = (
        f'<div class="flag-detail" style="font-size:0.82rem; color:{TEXT_DIM}; '
        f'margin-top:0.3rem;">{detail}</div>'
    )

    # Recommendation (optional)
    rec = flag.get("recommendation", "")
    rec_line = ""
    if rec:
        rec_line = (
            f'<div class="flag-recommendation" style="font-size:0.78rem; font-style:italic; '
            f'color:{BYST_BRIGHT}; margin-top:0.25rem;">{rec}</div>'
        )

    return (
        f'<div class="flag-card {card_class}">'
        f"<div>{badge}{type_label}</div>"
        f"{player_line}"
        f"{detail_line}"
        f"{rec_line}"
        f"</div>"
    )


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

def main() -> None:
    inject_css()
    page_header()
    page_title("AGENT FLAGS", "Prospect audit intelligence")

    # --- Load audit files ---
    audit_files = list_audit_files()

    if not audit_files:
        st.info("No audit files found. Run the weekly pipeline to generate audit data.")
        page_footer()
        return

    # --- Audit week selector ---
    audit_labels = []
    for f in audit_files:
        d = extract_date_from_filename(f)
        audit_labels.append(d if d else f.name)

    selected_label = st.selectbox("Audit Week", audit_labels)
    selected_idx = audit_labels.index(selected_label)
    selected_file = audit_files[selected_idx]
    selected_date = audit_labels[selected_idx]

    audit = load_audit(str(selected_file))
    summary = audit.get("summary", {})
    flags = audit.get("flags", [])

    # --- Summary cards ---
    total = summary.get("total_flags", len(flags))
    high = summary.get("high_priority", 0)
    medium = summary.get("medium_priority", 0)
    low = summary.get("low_priority", 0)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(metric_card(str(total), "Total Flags"), unsafe_allow_html=True)

    with c2:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value" style="color:{RED};">{high}</div>'
            f'<div class="metric-label">High Priority</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value" style="color:{GOLD};">{medium}</div>'
            f'<div class="metric-label">Medium Priority</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value" style="color:rgba(255,255,255,0.35);">{low}</div>'
            f'<div class="metric-label">Low Priority</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    # --- Filters ---
    fc1, fc2 = st.columns(2)
    with fc1:
        priority_options = ["All", "HIGH", "MEDIUM", "LOW"]
        selected_priority = st.selectbox("Priority", priority_options)
    with fc2:
        flag_types = sorted({f.get("type", "UNKNOWN") for f in flags})
        type_options = ["All"] + flag_types
        selected_type = st.selectbox("Flag Type", type_options)

    # Apply filters
    filtered = flags
    if selected_priority != "All":
        filtered = [f for f in filtered if f.get("priority", "").upper() == selected_priority]
    if selected_type != "All":
        filtered = [f for f in filtered if f.get("type", "") == selected_type]

    # --- Section header ---
    section_header(f"Flags \u2014 {selected_date}")

    # --- Flag cards ---
    if not filtered:
        st.markdown(
            f'<div style="color:{TEXT_DIM}; font-size:0.85rem; padding:1rem 0;">'
            f"No flags match the current filters.</div>",
            unsafe_allow_html=True,
        )
    else:
        for flag in filtered:
            st.markdown(_flag_card_html(flag), unsafe_allow_html=True)

    # --- Footer ---
    st.markdown(
        f'<div style="text-align:center; color:{TEXT_MUTED}; font-size:0.72rem; '
        f'letter-spacing:0.06em; margin-top:1.5rem;">'
        f"Showing {len(filtered)} of {len(flags)} flags &middot; {selected_date}</div>",
        unsafe_allow_html=True,
    )

    page_footer()


main()
