import pandas as pd
import streamlit as st

from src.dashboard.utils.db import (
    get_company_list,
    get_documents,
)

# =============================================================================
# Page Config
# =============================================================================

st.set_page_config(
    page_title="Annual Reports",
    layout="wide",
)

st.title("📄 Annual Reports")

st.markdown(
    """
    Browse and download company annual reports.
    """
)

# =============================================================================
# Load Companies
# =============================================================================

companies = get_company_list()

if companies.empty:
    st.error("No companies found.")
    st.stop()

# =============================================================================
# Company Selector
# =============================================================================

company_options = {
    row["company_name"]: row["id"]
    for _, row in companies.iterrows()
}

selected_company_name = st.selectbox(
    "Select Company",
    options=list(company_options.keys()),
)

selected_company_id = company_options[selected_company_name]

# =============================================================================
# Load Reports
# =============================================================================

reports_df = get_documents(selected_company_id)

st.divider()

st.subheader("Available Annual Reports")

if reports_df.empty:

    st.warning(
        "No annual reports available for this company."
    )

    st.stop()

# =============================================================================
# Availability Status
# =============================================================================

available_count = 0
unavailable_count = 0

display_rows = []

for _, row in reports_df.iterrows():

    year = row["year"]

    report_url = row["annual_report"]

    report_available = (
        pd.notna(report_url)
        and str(report_url).strip() != ""
    )

    if report_available:

        available_count += 1

        status = "Available"

        link = report_url

    else:

        unavailable_count += 1

        status = "Unavailable"

        link = ""

    display_rows.append(
        {
            "Year": year,
            "Status": status,
            "Annual Report": link,
        }
    )

display_df = pd.DataFrame(display_rows)

# =============================================================================
# Statistics
# =============================================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Available Reports",
        available_count,
    )

with col2:
    st.metric(
        "Unavailable Reports",
        unavailable_count,
    )

with col3:
    st.metric(
        "Total Reports",
        len(display_df),
    )

st.divider()

# =============================================================================
# Report List
# =============================================================================

for _, row in display_df.iterrows():

    year = row["Year"]

    status = row["Status"]

    url = row["Annual Report"]

    col1, col2, col3 = st.columns(
        [1, 1, 4]
    )

    with col1:
        st.write(f"**{year}**")

    with col2:

        if status == "Available":

            st.success("Available")

        else:

            st.error("Unavailable")

    with col3:

        if status == "Available":

            st.markdown(
                f"[📥 Open Annual Report]({url})"
            )

        else:

            st.caption(
                "Report unavailable"
            )

# =============================================================================
# CSV Download
# =============================================================================

st.divider()

csv = display_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Download Report List (CSV)",
    data=csv,
    file_name=f"{selected_company_id}_annual_reports.csv",
    mime="text/csv",
)

# =============================================================================
# Raw Data
# =============================================================================

with st.expander(
    "View Report Data"
):

    st.dataframe(
        display_df,
        use_container_width=True,
    )