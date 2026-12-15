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
# Multi-page navigation with DI / D2 sections
# ---------------------------------------------------------------------------
pages = {
    "DI": [
        st.Page("dashboard_pages/0_Home.py", title="Home", default=True),
        st.Page("dashboard_pages/1_Daily_Performers.py", title="Daily Performers"),
        st.Page("dashboard_pages/2_Weekly_Prospects.py", title="Weekly Prospects"),
        st.Page("dashboard_pages/3_All_Players.py", title="All Players"),
        st.Page("dashboard_pages/4_Agent_Flags.py", title="Agent Flags"),
        st.Page("dashboard_pages/5_Reference.py", title="Reference"),
    ],
    "D2": [
        st.Page("dashboard_pages/d2_0_Home.py", title="D2 Home"),
        st.Page("dashboard_pages/d2_1_Weekly_Prospects.py", title="D2 Weekly Prospects"),
        st.Page("dashboard_pages/d2_2_All_Players.py", title="D2 All Players"),
        st.Page("dashboard_pages/d2_3_Agent_Flags.py", title="D2 Agent Flags"),
        st.Page("dashboard_pages/d2_4_Reference.py", title="D2 Reference"),
    ],
}

pg = st.navigation(pages, position="sidebar")
pg.run()
