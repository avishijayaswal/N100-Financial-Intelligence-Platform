"""
N100 Financial Intelligence Platform
Sprint 4

Main Streamlit Application
"""


import streamlit as st

# =============================================================================
# Page Configuration
# =============================================================================

st.set_page_config(
    page_title="Nifty 100 Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# Navigation (Streamlit 1.5x)
# =============================================================================

pages = [
    st.Page("../../pages/01_home.py", title="Home", icon="🏠"),
    st.Page("../../pages/02_profile.py", title="Company Profile", icon="🏢"),
    st.Page("../../pages/03_screener.py", title="Screener", icon="🔎"),
    st.Page("../../pages/04_peers.py", title="Peer Comparison", icon="📊"),
    st.Page("../../pages/05_trends.py", title="Trend Analysis", icon="📈"),
    st.Page("../../pages/06_sectors.py", title="Sector Analysis", icon="🏭"),
    st.Page("../../pages/07_capital.py", title="Capital Allocation", icon="💰"),
    st.Page("../../pages/08_reports.py", title="Annual Reports", icon="📄"),
]

navigation = st.navigation(pages)

# =============================================================================
# Landing Header
# =============================================================================

st.title("N100 Financial Intelligence Platform")

st.markdown("""
Welcome to the **N100 Financial Intelligence Platform**.

This dashboard provides interactive analytics for all Nifty 100 companies.

Use the sidebar to navigate between the available screens.
""")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Dashboard Screens")

    st.markdown("""
- Home
- Company Profile
- Screener
- Peer Comparison
- Trend Analysis
- Sector Analysis
- Capital Allocation
- Annual Reports
""")

with col2:
    st.subheader("Sprint 4")

    st.info("""
Current Sprint

• Streamlit Dashboard

• Financial Analytics

• Interactive Charts

• Valuation Module
""")

st.divider()

st.success("Select a page from the sidebar to begin.")

# =============================================================================
# Run Selected Page
# =============================================================================

navigation.run()
