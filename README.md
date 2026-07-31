# N100 Financial Intelligence Platform

A comprehensive financial intelligence and analytics platform for **92 Nifty 100 companies**, built using Python, SQLite, Streamlit, FastAPI, and Pandas.

The platform provides financial statement analysis, KPI computation, company screening, peer comparison, valuation analysis, clustering, REST APIs, and interactive dashboards through a modular, production-ready architecture.

---

# Project Overview

The **N100 Financial Intelligence Platform** is an end-to-end financial analytics project that transforms raw company financial data into actionable insights.

The project consists of:

- Data ingestion and validation
- Financial ratio computation
- CAGR analysis
- Cash Flow Intelligence
- Company clustering
- Financial screener
- Peer comparison engine
- Valuation analysis
- Interactive Streamlit dashboard
- FastAPI REST API
- Automated testing and quality assurance
- PDF report generation

The platform currently supports **92 Nifty 100 companies** with historical financial data spanning multiple years.

---

# Features

## Financial Analytics

- Financial Ratio Engine
- Revenue CAGR
- PAT CAGR
- EPS CAGR
- Cash Flow Intelligence
- Composite Quality Score
- Capital Allocation Analysis
- Valuation Metrics
- Free Cash Flow Yield
- Portfolio Statistics

---

## Dashboard

- Home Dashboard
- Company Profile
- Financial Screener
- Peer Comparison
- Trend Analysis
- Sector Analysis
- Capital Allocation
- Annual Reports

---

## REST API

The project exposes **16 FastAPI endpoints** including:

- Health
- Companies
- Company Profile
- Profit & Loss
- Balance Sheet
- Cash Flow
- Financial Ratios
- Screener
- Sector Analysis
- Peer Comparison
- Portfolio Statistics
- Market Cap
- Documents
- Tearsheet Download
- Valuation
- OpenAPI Documentation

---

## Machine Learning

- KMeans Clustering
- Five Company Archetypes
- StandardScaler Normalization
- Sector Median Imputation
- Distance from Centroid Calculation
- Elbow Curve Generation

---

## Reporting

- Company Tearsheets
- Sector Reports
- Portfolio Reports
- Radar Charts
- CSV Exports
- Excel Reports

---

# Technology Stack

| Category | Technologies |
|-----------|--------------|
| Language | Python 3 |
| Database | SQLite |
| Dashboard | Streamlit |
| API | FastAPI |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualization | Plotly, Matplotlib |
| Testing | Pytest |
| Code Quality | Black, Ruff |
| Excel Support | OpenPyXL |
| IDE | VS Code |

---

# Project Structure

```text
N100 FINANCIAL INTELLIGENCE PLATFORM
│
├── config/
│   ├── screener_config.yaml
│   ├── logging_config.yaml
│   └── .env.template
│
├── data/
│   ├── raw/
│   └── supporting/
│
├── docs/
│   ├── analyst_guide.pdf
│   └── openapi.json
│
├── output/
│   ├── screener_output.xlsx
│   ├── peer_comparison.xlsx
│   ├── portfolio_stats.csv
│   ├── cluster_labels.csv
│   ├── outlier_report.csv
│   └── final_deliverables/
│
├── reports/
│   ├── elbow_plot.png
│   ├── correlation_heatmap.png
│   ├── pytest_report.html
│   ├── tearsheets/
│   ├── sector/
│   └── radar_charts/
│
├── src/
│   ├── analytics/
│   ├── api/
│   ├── dashboard/
│   ├── etl/
│   ├── nlp/
│   ├── reports/
│   ├── screener/
│   └── utils/
│
├── tests/
│   ├── api/
│   ├── dq/
│   ├── etl/
│   ├── kpi/
│   └── performance/
│
├── nifty100.db
├── requirements.txt
└── README.md
```

---

# Installation

Clone the repository:

```bash
git clone <repository-url>
```

Navigate to the project directory:

```bash
cd "N100 FINANCIAL INTELLIGENCE PLATFORM"
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment (Windows):

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Database

The project uses a local SQLite database:

```
nifty100.db
```

The database contains all processed financial data required by the dashboard, analytics engine, and REST API.

---

# Running the ETL Pipeline

Run the ETL modules as required to refresh processed data:

```bash
python -m src.etl.loader
```

```bash
python -m src.analytics.populate_financial_ratios
```

These scripts load source data and regenerate computed financial metrics.

---

# Running the Dashboard

Launch the Streamlit dashboard:

```bash
streamlit run src/dashboard/app.py
```

The dashboard will start on:

```
http://localhost:8501
```

---

# Running the REST API

Launch the FastAPI server:

```bash
uvicorn src.api.main:app --reload
```

The API will be available at:

```
http://localhost:8000
```

Swagger UI:

```
http://localhost:8000/docs
```

ReDoc:

```
http://localhost:8000/redoc
```

---

# API Overview

The REST API provides endpoints for:

- Health Monitoring
- Company Profiles
- Financial Statements
- Financial Ratios
- Company Screening
- Sector Analysis
- Peer Comparison
- Portfolio Statistics
- Valuation Multiples
- Annual Reports
- PDF Tearsheets

---

# Dashboard Modules

## Home

Portfolio overview, KPI cards, sector summaries, and quality leaders.

### Company Profile

Detailed company information with financial history, ratios, charts, and qualitative insights.

### Financial Screener

Filter companies using multiple financial metrics with predefined screening presets.

### Peer Comparison

Benchmark companies within peer groups using tables and radar charts.

### Trend Analysis

Historical visualization of key financial metrics.

### Sector Analysis

Sector-level comparisons and median KPI analysis.

### Capital Allocation

Interactive visualization of capital allocation patterns.

### Annual Reports

Browse and access annual report links for all companies.

---

# Testing

Run the complete test suite:

```bash
pytest tests/ -v
```

Generate an HTML report:

```bash
pytest tests/ --html=reports/pytest_report.html
```

The project includes tests for:

- ETL
- Financial Ratios
- Data Quality
- REST API
- Performance
- Integration

---

# Code Quality

Format the code:

```bash
black src/ tests/
```

Run static analysis:

```bash
ruff check src/ tests/
```

---

# Generated Outputs

The project generates:

- cluster_labels.csv
- portfolio_stats.csv
- outlier_report.csv
- screener_output.xlsx
- peer_comparison.xlsx
- valuation_summary.xlsx
- pytest_report.html
- elbow_plot.png
- correlation_heatmap.png
- 92 Company Tearsheets
- Sector Reports
- Portfolio Reports

---

# Architecture

```
Raw Excel Files
        │
        ▼
ETL Pipeline
        │
        ▼
SQLite Database
        │
        ├──────────────┐
        ▼              ▼
Analytics Engine   FastAPI
        │              │
        ▼              ▼
Streamlit Dashboard  REST API
        │
        ▼
Reports & Visualizations
```

---

# Sprint Summary

### Sprint 1

- Data Ingestion
- Database Creation
- Data Validation

### Sprint 2

- Financial Ratio Engine
- CAGR Engine
- Cash Flow Intelligence

### Sprint 3

- Screener Engine
- Peer Comparison
- Portfolio Analytics

### Sprint 4

- Interactive Dashboard
- Valuation Module
- Reporting

### Sprint 5

- NLP Analysis
- PDF Generation
- Cash Flow Intelligence

### Sprint 6

- Company Clustering
- FastAPI REST API
- API Testing
- Performance Testing
- Documentation
- Quality Assurance

---

# Future Enhancements

- Live Market Data Integration
- User Authentication
- Watchlists
- Portfolio Tracking
- DCF Valuation
- AI-powered Financial Insights
- Real-time Stock Price Updates
- Cloud Deployment

---

# Author

**Avishi Jayaswal**

B.Com (Honours) – Business Analytics

Financial Analytics | Python | SQLite | FastAPI | Streamlit | Data Visualization

---

# 📄 License

This project was developed as part of an academic and internship program for educational purposes.