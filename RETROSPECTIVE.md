# Sprint 4 Retrospective

## Sprint Information

**Sprint:** Sprint 4

**Duration:** Days 22–28

**Epics:** Epic 05 – Streamlit Dashboard & Epic 06 – Valuation Module

**Sprint Goal:**

Develop a fully functional Streamlit dashboard for the N100 Financial Intelligence Platform, integrate financial analytics modules, implement valuation analysis, and deliver a production-ready analytics application.

---

# Sprint Outcome

Sprint 4 was completed successfully. The project achieved the planned objectives by delivering an interactive multi-page Streamlit dashboard along with a valuation engine capable of generating company-level valuation summaries and market-based classification flags.

The dashboard integrates previously developed analytics modules without duplicating business logic and uses a shared database access layer to ensure consistency and maintainability.

---

# Major Deliverables

## Dashboard

- Home Dashboard
- Company Profile
- Financial Screener
- Peer Comparison
- Trend Analysis
- Sector Analysis
- Capital Allocation Dashboard
- Annual Reports Dashboard

---

## Analytics

- Financial Ratio Engine Integration
- CAGR Integration
- Cash Flow KPI Integration
- Composite Quality Score Integration
- Capital Allocation Analysis
- Valuation Module

---

## Generated Outputs

- valuation_summary.xlsx
- valuation_flags.csv
- screener_output.xlsx
- peer_comparison.xlsx
- capital_allocation.csv

---

# Technical Challenges

Several challenges were encountered during Sprint 4, including:

- Streamlit import path configuration
- Database integration across multiple dashboard pages
- DataFrame column mismatches during UI development
- Missing value handling for incomplete financial records
- Dashboard layout consistency
- Peer comparison integration issues
- Valuation calculations using historical market data

Each issue was resolved through debugging, improved data validation, and reuse of existing analytics modules.

---

# UX Decisions

The following design decisions were implemented to improve usability:

- Consistent page layout across all dashboard screens
- Sidebar navigation for quick access
- Interactive Plotly visualizations
- KPI cards for key financial metrics
- CSV download functionality
- Friendly messages for unavailable data
- Cached database queries using Streamlit cache

---

# Performance Findings

Performance testing confirmed that:

- Dashboard pages loaded successfully without runtime errors.
- Cached database queries significantly reduced repeated loading time.
- Interactive Plotly charts rendered efficiently for all supported companies.
- Financial screening remained responsive while applying multiple filters.
- Output reports were generated successfully for all companies.

---

# Lessons Learned

This sprint provided practical experience in:

- Building production-style analytics dashboards
- Structuring reusable Python modules
- Integrating SQLite with Streamlit
- Financial data analysis and visualization
- Debugging complex data integration issues
- Creating maintainable and modular software architecture

---

# Future Improvements

Potential future enhancements include:

- Live market data integration
- User authentication
- Portfolio tracking
- Watchlist functionality
- DCF valuation model
- AI-assisted financial insights
- Cloud deployment
- Mobile-responsive dashboard

---

# Sprint Conclusion

Sprint 4 successfully delivered a complete financial intelligence dashboard and valuation module for the N100 Financial Intelligence Platform. All planned dashboard pages, analytics modules, valuation outputs, and documentation were completed, resulting in a production-ready analytics application suitable for demonstration and future enhancements.