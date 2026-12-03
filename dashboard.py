"""
BYST Agency Dashboard — Main Streamlit entry point.
"""
import streamlit as st

st.set_page_config(
    page_title="BYST Agency Dashboard",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Multi-page navigation (Streamlit ≥ 1.35)
# ---------------------------------------------------------------------------
pg = st.navigation(
    [
        st.Page("dashboard_pages/0_Home.py", title="Home", default=True),
        st.Page("dashboard_pages/1_Daily_Performers.py", title="Daily Performers"),
        st.Page("dashboard_pages/2_Weekly_Prospects.py", title="Weekly Prospects"),
        st.Page("dashboard_pages/3_All_Players.py", title="All Players"),
        st.Page("dashboard_pages/4_Agent_Flags.py", title="Agent Flags"),
        st.Page("dashboard_pages/5_Reference.py", title="Reference"),
    ]
)

pg.run()
