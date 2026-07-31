# N100 Financial Intelligence Platform

# Analyst Guide

**Version:** 1.0

**Sprint:** Sprint 6

**Author:** Avishi Jayaswal

---

# Table of Contents

1. Introduction
2. Project Overview
3. System Requirements
4. Installation & Setup
5. Project Structure
6. Database Overview
7. Running the ETL Pipeline
8. Running the Streamlit Dashboard
9. Running the FastAPI Server
10. Dashboard Navigation
11. Home Dashboard
12. Company Profile
13. Financial Screener
14. Peer Comparison
15. Trend Analysis
16. Sector Analysis
17. Capital Allocation
18. Annual Reports
19. PDF Tearsheets
20. REST API Guide
21. API Examples
22. Troubleshooting
23. Frequently Asked Questions
24. Appendix

---

# 1. Introduction

The N100 Financial Intelligence Platform is a comprehensive financial analytics system developed for analysing companies listed within the Nifty 100 universe. The platform combines historical financial statements, financial ratio analysis, cash flow analytics, company screening, valuation techniques, peer comparison, clustering algorithms, and interactive visualisations into a single integrated application.

The objective of the platform is to simplify financial analysis by providing a centralised interface where users can explore company performance, compare businesses across industries, identify financially strong companies, and generate professional reports without requiring advanced programming knowledge.

The application has been developed using Python and follows a modular architecture that separates data ingestion, analytics, dashboard components, REST APIs, and reporting modules.

This guide explains how analysts can install, operate, and troubleshoot every component of the platform.

---

# 2. Project Overview

The platform is organised into several independent modules that work together.

These modules include:

- ETL Pipeline
- SQLite Database
- Financial Analytics Engine
- Cash Flow Intelligence
- Financial Ratio Engine
- Company Clustering
- Streamlit Dashboard
- FastAPI REST API
- Reporting Engine
- Testing Framework

Each module performs a specific responsibility while sharing a common database. This design improves maintainability, scalability, and code reuse.

---

## Main Capabilities

The platform provides:

- Historical financial statement analysis
- Financial ratio computation
- Revenue, PAT and EPS CAGR calculations
- Cash flow quality assessment
- Capital allocation analysis
- Company quality scoring
- Company screening
- Peer comparison
- Sector analysis
- Company clustering using KMeans
- Interactive dashboards
- REST API access
- PDF report generation
- Automated testing

---

# 3. System Requirements

The recommended environment for running the platform is shown below.

| Component | Recommended Version |
|------------|--------------------|
| Operating System | Windows 10 / Windows 11 |
| Python | 3.14 or later |
| SQLite | Latest |
| Streamlit | Latest Stable |
| FastAPI | Latest Stable |
| Pandas | Latest Stable |
| NumPy | Latest Stable |
| Plotly | Latest Stable |
| Scikit-learn | Latest Stable |
| Pytest | Latest Stable |
| VS Code | Latest Stable |

---

## Hardware Requirements

Minimum:

- Dual Core Processor
- 8 GB RAM
- 2 GB free storage

Recommended:

- Quad Core Processor
- 16 GB RAM
- SSD Storage

---

# 4. Installation & Setup

## Step 1

Clone the project repository.

```bash
git clone <repository-url>
```

Move into the project directory.

```bash
cd "N100 FINANCIAL INTELLIGENCE PLATFORM"
```

---

## Step 2

Create a virtual environment.

```bash
python -m venv venv
```

---

## Step 3

Activate the virtual environment.

Windows

```bash
venv\Scripts\activate
```

---

## Step 4

Install all required packages.

```bash
pip install -r requirements.txt
```

---

## Step 5

Verify that the SQLite database exists.

```
nifty100.db
```

The dashboard and API both depend on this database.

---

# 5. Project Structure

The project follows a modular architecture.

```
N100 FINANCIAL INTELLIGENCE PLATFORM

config/

data/

docs/

output/

reports/

src/

tests/

requirements.txt

README.md

nifty100.db
```

---

## Source Code

The source directory contains all production code.

```
src/

analytics/

api/

dashboard/

etl/

nlp/

reports/

utils/
```

Each module has a dedicated responsibility.

---

# 6. Database Overview

The project uses SQLite as its primary database.

Database file:

```
nifty100.db
```

The database stores processed financial information for all companies.

Primary tables include:

- companies
- sectors
- profitandloss
- balancesheet
- cashflow
- financial_ratios
- market_cap
- documents
- peer_groups
- analysis

The dashboard and API retrieve information directly from these tables through shared helper functions.

---

## Data Flow

```
Excel Files
      │
      ▼
ETL Pipeline
      │
      ▼
SQLite Database
      │
      ├───────────────┐
      ▼               ▼
Analytics        REST API
      │               │
      ▼               ▼
Dashboard      Reports
```

---

# 7. Running the ETL Pipeline

The ETL pipeline imports raw financial data into the SQLite database and computes derived analytics.

Typical workflow:

1. Load Excel files.
2. Validate data.
3. Normalise year formats.
4. Populate database tables.
5. Compute financial ratios.
6. Generate analytical outputs.

Run the loader:

```bash
python -m src.etl.loader
```

Populate financial ratios:

```bash
python -m src.analytics.populate_financial_ratios
```

Additional analytical scripts may be executed depending on the required outputs.

---

## ETL Outputs

Successful execution produces:

- Updated database
- Financial ratios
- KPI calculations
- Screener outputs
- Cluster labels
- Report files

---

# 8. Running the Streamlit Dashboard

The dashboard provides an interactive interface for financial analysis.

Launch the dashboard using:

```bash
streamlit run src/dashboard/app.py
```

After startup, open:

```
http://localhost:8501
```

The dashboard home page will be displayed.

---

## Dashboard Layout

The dashboard contains eight major sections.

- Home
- Company Profile
- Financial Screener
- Peer Comparison
- Trend Analysis
- Sector Analysis
- Capital Allocation
- Annual Reports

Each page focuses on a specific analytical workflow.

---

# 9. Running the FastAPI Server

The project includes a REST API for programmatic access.

Start the API server.

```bash
uvicorn src.api.main:app --reload
```

By default, the server runs at:

```
http://localhost:8000
```

---

## API Documentation

Interactive Swagger documentation is available at:

```
http://localhost:8000/docs
```

Alternative ReDoc documentation:

```
http://localhost:8000/redoc
```

These interfaces allow users to explore all available endpoints, parameters, and response formats without writing client code.

---

## Health Endpoint

The API includes a health endpoint that confirms server availability and database connectivity.

Example endpoint:

```
GET /api/v1/health
```

A successful response returns information such as application status, uptime, database row counts, and version details.

---

The following sections explain each dashboard page, API endpoint, report generation feature, and common troubleshooting procedures in detail.

# 10. Dashboard Navigation

The Streamlit dashboard is the primary interface for interacting with the platform. It allows analysts to explore company fundamentals, compare businesses, analyse trends, and generate reports without writing SQL queries or Python code.

The navigation menu is located on the left side of the application. Each page is dedicated to a specific analytical task.

The dashboard consists of the following modules:

- Home
- Company Profile
- Financial Screener
- Peer Comparison
- Trend Analysis
- Sector Analysis
- Capital Allocation
- Annual Reports

The following sections explain each module in detail.

---

# 11. Home Dashboard

The Home page provides a high-level overview of the entire Nifty 100 universe.

It is intended to give analysts an immediate understanding of the current dataset before drilling into individual companies.

Typical information displayed includes:

- Total companies available
- Sector distribution
- Key performance indicators
- Summary statistics
- Portfolio-wide metrics
- Visual charts

The Home dashboard is useful for quickly understanding the composition of the database and identifying broad trends.

---

## Typical Workflow

1. Launch the dashboard.
2. Open the Home page.
3. Review summary KPI cards.
4. Observe sector-level distributions.
5. Identify companies for deeper analysis.

---

# 12. Company Profile

The Company Profile page provides a comprehensive view of an individual company.

Users begin by selecting a company from the available list.

The dashboard then retrieves all available information related to that company from the database.

Information typically includes:

- Company name
- Sector
- Sub-sector
- Business description
- Website
- Financial ratios
- Historical performance
- Profitability metrics
- Cash flow metrics
- Growth metrics
- Pros
- Cons

---

## Financial Statement History

Historical information may include:

- Profit & Loss
- Balance Sheet
- Cash Flow Statement

This allows analysts to study long-term financial performance rather than relying solely on the latest year's data.

---

## Key Performance Indicators

Important KPIs commonly displayed include:

- Return on Equity (ROE)
- Return on Capital Employed (ROCE)
- Operating Profit Margin
- Net Profit Margin
- Debt to Equity
- Interest Coverage
- Asset Turnover
- Free Cash Flow
- Earnings Per Share
- Book Value Per Share

These metrics help users evaluate profitability, leverage, efficiency, and shareholder returns.

---

## Visualisations

Interactive charts may include:

- Revenue trend
- Net profit trend
- Operating margin trend
- ROE trend
- Cash flow trend

Charts support zooming and interactive exploration.

---

# 13. Financial Screener

The Financial Screener enables users to filter companies based on predefined financial criteria.

Instead of manually reviewing every company, analysts can specify screening conditions and instantly generate a shortlist.

---

## Available Filters

Typical filters include:

- Minimum ROE
- Maximum Debt to Equity
- Minimum Free Cash Flow
- Minimum Revenue CAGR
- Minimum PAT CAGR
- Maximum P/E Ratio
- Sector
- Market Capitalisation Category

---

## Screening Process

1. Select filter values.
2. Apply the screener.
3. Review matching companies.
4. Sort results if required.
5. Export results to Excel or CSV.

---

## Example

An analyst searching for financially strong companies may configure the screener as follows:

- ROE greater than 15%
- Debt to Equity less than 0.5
- Positive Free Cash Flow
- Revenue CAGR above 10%

The resulting company list can then be exported for further analysis.

---

# 14. Peer Comparison

Peer Comparison allows users to compare companies operating within the same industry or business group.

Each peer group consists of comparable companies selected for benchmarking purposes.

---

## Comparison Metrics

Typical metrics include:

- ROE
- ROCE
- Revenue CAGR
- PAT CAGR
- EPS
- Debt to Equity
- Operating Margin
- Net Profit Margin
- Free Cash Flow
- Interest Coverage

---

## Percentile Rankings

Each company is assigned percentile rankings relative to its peers.

This helps determine whether a company performs above or below industry averages.

---

## Radar Charts

Radar charts provide a visual comparison across multiple KPIs.

The chart usually compares:

- Selected Company
- Peer Average
- Benchmark Company

This makes strengths and weaknesses immediately visible.

---

# 15. Trend Analysis

The Trend Analysis page focuses on historical performance.

Instead of displaying only current metrics, it visualises how financial performance has changed over time.

Typical trends include:

- Revenue
- Net Profit
- EPS
- ROE
- Operating Margin
- Cash Flow
- Debt

Users may choose multiple metrics for comparison.

---

## Benefits

Trend analysis helps identify:

- Sustainable growth
- Earnings consistency
- Margin expansion
- Cyclical behaviour
- Financial deterioration

Historical analysis often provides better investment insights than single-year snapshots.

---

# 16. Sector Analysis

Sector Analysis compares companies at the industry level.

Instead of analysing one company, analysts can evaluate an entire sector.

Examples include:

- Information Technology
- Banking
- Pharmaceuticals
- FMCG
- Energy
- Metals
- Automobiles

---

## Available Information

Typical sector statistics include:

- Number of companies
- Median ROE
- Median P/E
- Median Debt to Equity
- Median Operating Margin

This allows users to benchmark sectors against one another.

---

## Company Listings

Users can also view all companies belonging to a selected sector along with their latest financial metrics.

---

# 17. Capital Allocation

Capital Allocation evaluates how companies utilise internally generated cash.

The module focuses on identifying management's capital allocation strategy.

Possible observations include:

- Debt Reduction
- Capacity Expansion
- Dividend Distribution
- Shareholder Returns
- Reinvestment
- Cash Accumulation

These patterns assist analysts in understanding long-term management decisions.

---

## Visualisations

Capital Allocation may be displayed using:

- Treemaps
- Bar Charts
- Interactive summaries

These visualisations simplify comparison across companies.

---

# 18. Annual Reports

The Annual Reports module provides quick access to company reports stored within the database.

Each company may contain links to annual reports for multiple financial years.

---

## Available Information

Each record generally contains:

- Company Name
- Financial Year
- Annual Report Link
- URL Validation Status

Users can open reports directly using the stored links.

---

## Benefits

This feature eliminates the need to manually search company websites for historical reports.

It also serves as a useful reference while validating computed financial metrics.

---

# 19. PDF Tearsheets

The platform generates professionally formatted PDF tearsheets for every company.

Each tearsheet summarises key financial information on a small number of pages.

Typical contents include:

- Company overview
- Financial ratios
- Revenue trends
- Profit trends
- Cash flow summary
- Valuation metrics
- Pros
- Cons

---

## Usage

Users can access tearsheets through:

- Dashboard
- API endpoint
- Reports directory

These reports are useful for presentations, research, and investment discussions.

---

The next section explains how to interact with the REST API, including example requests, expected responses, and troubleshooting guidance.

# 20. REST API Guide

The platform exposes a REST API built using FastAPI. The API allows external applications, dashboards, and scripts to retrieve financial data directly from the SQLite database.

The API follows REST principles and returns responses in JSON format.

By default, the server runs on:

```
http://localhost:8000
```

Interactive API documentation is available at:

```
http://localhost:8000/docs
```

Alternative documentation is available at:

```
http://localhost:8000/redoc
```

---

## Available Endpoint Categories

The API includes endpoints for:

- Health
- Companies
- Financial Statements
- Financial Ratios
- Screener
- Sectors
- Peer Comparison
- Portfolio Statistics
- Market Capitalisation
- Documents
- Company Tearsheets

---

## Common Response Codes

| Status Code | Meaning |
|-------------|---------|
| 200 | Request completed successfully |
| 400 | Invalid request parameters |
| 404 | Requested resource not found |
| 500 | Internal server error |

---

# 21. Example API Requests

The following examples demonstrate common API requests using `curl`.

---

## Health Check

```bash
curl http://localhost:8000/api/v1/health
```

Purpose:

- Verify that the API server is running.
- Confirm database connectivity.
- Retrieve application status information.

---

## List All Companies

```bash
curl http://localhost:8000/api/v1/companies
```

This endpoint returns all available companies together with summary information.

---

## Retrieve Company Profile

```bash
curl http://localhost:8000/api/v1/companies/TCS
```

This endpoint returns the latest company profile and financial information for the specified ticker.

---

## Profit & Loss History

```bash
curl http://localhost:8000/api/v1/companies/TCS/pl
```

Returns historical Profit & Loss records.

---

## Balance Sheet History

```bash
curl http://localhost:8000/api/v1/companies/TCS/bs
```

Returns historical Balance Sheet information.

---

## Cash Flow History

```bash
curl http://localhost:8000/api/v1/companies/TCS/cashflow
```

Returns historical Cash Flow data.

---

## Financial Ratios

```bash
curl http://localhost:8000/api/v1/companies/TCS/ratios
```

Returns computed financial ratios across available years.

---

## Screener

Example:

```bash
curl "http://localhost:8000/api/v1/screener?min_roe=15&max_de=0.5"
```

This request returns companies satisfying the specified screening criteria.

---

## Sector Information

```bash
curl http://localhost:8000/api/v1/sectors
```

Returns sector-level summary statistics.

---

## Companies Within a Sector

```bash
curl http://localhost:8000/api/v1/sectors/IT/companies
```

Returns companies belonging to the specified sector.

---

## Peer Comparison

```bash
curl http://localhost:8000/api/v1/peers/IT
```

Returns companies belonging to the requested peer group.

---

## Portfolio Statistics

```bash
curl http://localhost:8000/api/v1/portfolio/stats
```

Returns percentile statistics for the portfolio.

---

## Company Documents

```bash
curl http://localhost:8000/api/v1/companies/TCS/documents
```

Returns available annual report links for the selected company.

---

## Company Tearsheet

```bash
curl http://localhost:8000/api/v1/companies/TCS/tearsheet
```

Downloads the pre-generated PDF tearsheet.

---

# 22. Troubleshooting

The following table lists common issues encountered while using the platform.

| Problem | Possible Cause | Recommended Solution |
|----------|----------------|----------------------|
| Dashboard does not open | Streamlit server not running | Start the dashboard using `streamlit run src/dashboard/app.py` |
| API unavailable | FastAPI server not running | Start the API using `uvicorn src.api.main:app --reload` |
| Database error | Missing or incorrect database path | Verify that `nifty100.db` exists in the project directory |
| Empty dashboard tables | Database not populated | Execute the ETL pipeline and regenerate analytical outputs |
| Endpoint returns HTTP 404 | Invalid company ticker or sector | Verify the requested company or sector name |
| Endpoint returns HTTP 400 | Invalid query parameters | Review API documentation and parameter formats |
| Tests fail | Environment or dependency issue | Reinstall project dependencies and rerun the test suite |

---

## Streamlit Issues

If the dashboard does not load:

1. Verify the virtual environment is activated.
2. Confirm all dependencies are installed.
3. Ensure the database exists.
4. Restart the Streamlit server.

---

## FastAPI Issues

If the API cannot be accessed:

1. Verify that no other application is using port 8000.
2. Confirm the application starts without errors.
3. Review terminal logs for exception messages.
4. Access the Health endpoint to verify connectivity.

---

## Database Issues

If database queries fail:

- Confirm the SQLite database file exists.
- Verify that all required tables have been populated.
- Ensure ETL scripts completed successfully.

---

# 23. Frequently Asked Questions

## Which companies are included?

The platform currently supports 92 companies from the Nifty 100 dataset available for this project.

---

## Can new companies be added?

Yes. Additional companies can be imported by updating the source Excel files and rerunning the ETL pipeline.

---

## Can the database be replaced?

Yes. The application is designed to work with SQLite. Any compatible database containing the required schema can be used with appropriate configuration changes.

---

## How are financial ratios calculated?

Financial ratios are generated by the analytics engine using data from the Profit & Loss, Balance Sheet, and Cash Flow tables.

---

## What is the purpose of clustering?

KMeans clustering groups companies with similar financial characteristics into distinct financial archetypes. This helps analysts identify companies with comparable business profiles.

---

## How are screener results generated?

The screener applies user-defined filters to the latest available financial metrics and returns companies satisfying all selected conditions.

---

## Where are reports stored?

Generated reports are typically stored within the `reports/` and `output/` directories.

---

## How can the API be explored?

FastAPI automatically generates interactive documentation that can be accessed through the `/docs` endpoint.

---

# 24. Appendix

## Primary Source Files

The project is built using the following datasets:

- companies.xlsx
- profitandloss.xlsx
- balancesheet.xlsx
- cashflow.xlsx
- financial_ratios.xlsx
- market_cap.xlsx
- sectors.xlsx
- peer_groups.xlsx
- analysis.xlsx
- prosandcons.xlsx
- documents.xlsx
- stock_prices.xlsx

---

## Major Output Files

Typical outputs generated by the platform include:

- cluster_labels.csv
- screener_output.xlsx
- peer_comparison.xlsx
- portfolio_stats.csv
- outlier_report.csv
- valuation_summary.xlsx
- pytest_report.html
- elbow_plot.png
- correlation_heatmap.png
- Company tearsheets
- Sector reports

---

## Testing Summary

The project includes automated tests covering:

- ETL validation
- Financial ratio calculations
- Data quality rules
- REST API endpoints
- Integration testing
- Performance testing

These tests help ensure correctness, reliability, and maintainability throughout development.

---

# Conclusion

The N100 Financial Intelligence Platform provides an integrated environment for financial analysis, combining data engineering, analytics, machine learning, visualisation, reporting, and REST APIs into a single application.

By following the procedures described in this guide, analysts can install the platform, explore financial data, generate reports, interact with the REST API, and troubleshoot common operational issues.

The modular architecture allows the platform to be extended with additional datasets, analytical models, and visualisation features while maintaining a consistent workflow for end users.