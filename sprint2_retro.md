# Sprint 2 Retrospective

## Project

**N100 Financial Intelligence Platform**

## Sprint

**Sprint 2 – Epic 02: Financial Ratio Engine**

**Duration:** Day 08 – Day 14

---

# Sprint Goal

The objective of Sprint 2 was to build a reusable Financial Ratio Engine capable of computing key financial KPIs for all Nifty 100 companies across multiple financial years. The sprint focused on implementing production-quality financial calculations, handling edge cases, validating computed values, and populating the SQLite database with reusable analytics.

---

# Work Completed

## Day 08 – Profitability Ratios

Implemented reusable functions for:

* Net Profit Margin
* Operating Profit Margin
* Return on Equity (ROE)
* Return on Capital Employed (ROCE)
* Return on Assets (ROA)

Handled edge cases including zero sales, negative equity, and invalid capital employed.

---

## Day 09 – Leverage & Efficiency Ratios

Implemented:

* Debt-to-Equity Ratio
* High Leverage Flag
* Interest Coverage Ratio
* Debt-Free Label
* Interest Coverage Warning
* Net Debt
* Asset Turnover

Implemented Financial sector carve-outs where leverage-related warnings are suppressed because higher leverage is structurally normal for banks and financial institutions.

---

## Day 10 – CAGR Engine

Developed a reusable CAGR engine capable of calculating:

* Revenue CAGR
* PAT CAGR
* EPS CAGR

Implemented handling for all required edge cases:

* Positive to Positive
* Positive to Negative
* Negative to Positive
* Negative to Negative
* Zero Base
* Insufficient History

The engine returns both the CAGR value and an explanatory status flag for unsupported scenarios.

---

## Day 11 – Cash Flow KPIs

Implemented:

* Free Cash Flow
* CFO Quality Score
* CapEx Intensity
* FCF Conversion
* Capital Allocation Pattern Classifier

Generated the `output/capital_allocation.csv` report for all available company-year records.

---

## Day 12 – Financial Ratio Population

Integrated all reusable analytics modules into a single population script.

Successfully populated the `financial_ratios` SQLite table with computed KPI values for all available company-year records.

The table contains more than 1,100 populated rows covering profitability, leverage, efficiency, cash flow, and growth metrics.

---

## Day 13 – Validation Engine

Developed a validation engine to compare computed financial ratios with the reference values provided in the source dataset.

Generated:

* `output/ratio_edge_cases.log`
* `output/sector_roce_notes.csv`

Documented anomalies as one of the following:

* Data Source Issue
* Version Difference
* Formula Discrepancy

Confirmed that the current dataset contains **23 Financial sector companies**, which differs from the internship documentation that references 19 companies.

---

## Day 14 – Testing & Sprint Review

Completed all Sprint 2 validation activities.

Successfully:

* Executed all KPI unit tests
* Reviewed ratio validation logs
* Verified screener results
* Demonstrated populated financial ratios
* Completed Sprint retrospective

---

# Testing Summary

* KPI Unit Tests Passed: **51 / 51**
* Test Failures: **0**

Validation confirmed that reusable financial calculations operate correctly across normal scenarios and supported edge cases.

---

# Validation Results

Completed ratio validation for all companies.

Generated anomaly reports covering:

* ROCE differences
* ROE differences
* Financial sector handling

All identified anomalies were reviewed and categorized.

---

# Screener Validation

Executed the quality screener using the following criteria:

* Return on Equity (ROE) > 15%
* Debt-to-Equity Ratio < 1

Result:

* **41 qualifying companies**

The result falls within the expected range defined in the sprint requirements and represents financially stronger companies based on the selected filters.

---

# Technical Decisions

During Sprint 2, the following design decisions were adopted:

* Financial calculations implemented as reusable functions.
* Validation logic separated from KPI computation.
* CAGR edge cases return status flags instead of incorrect numerical values.
* Financial sector leverage exceptions handled separately.
* SQLite used as the single analytics database.
* Output reports generated for validation and review.

---

# Lessons Learned

This sprint reinforced several important software engineering practices:

* Modular design improves maintainability and reuse.
* Edge-case handling is as important as implementing core formulas.
* Automated testing increases confidence when refactoring financial calculations.
* Data validation is essential because source datasets may contain inconsistencies.
* Separating computation from validation produces a more reliable analytics pipeline.

---

# Deliverables

Completed deliverables include:

* `src/analytics/ratios.py`
* `src/analytics/cagr.py`
* `src/analytics/cashflow_kpis.py`
* `src/analytics/populate_financial_ratios.py`
* `src/analytics/ratio_edge_cases.py`
* `financial_ratios` SQLite table
* `output/capital_allocation.csv`
* `output/ratio_edge_cases.log`
* `output/sector_roce_notes.csv`
* KPI unit test suite

---

# Sprint Outcome

Sprint 2 successfully achieved its objective of building a reusable Financial Ratio Engine capable of calculating, validating, and storing financial KPIs for the Nifty 100 dataset.

The analytics pipeline is now ready to support the next phase of the project, where these KPIs will be used for company screening, ranking, and investment analysis.
