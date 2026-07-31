import pandas as pd


class DataValidator:

    def __init__(self):
        self.violations = []

    def log(self, rule_id, severity, message, company_id=None, year=None):
        self.violations.append(
            {
                "rule_id": rule_id,
                "severity": severity,
                "message": message,
                "company_id": company_id,
                "year": year,
            }
        )

    # =====================================================
    # DQ-01: Company ID uniqueness
    # =====================================================
    def check_dq01_company_id_uniqueness(self, companies_df):
        duplicates = companies_df[companies_df.duplicated(subset=["id"], keep=False)]

        for _, row in duplicates.iterrows():
            self.log("DQ-01", "CRITICAL", "Duplicate company ID", row["id"])

    # =====================================================
    # DQ-02: (company_id, year) uniqueness
    # =====================================================
    def check_dq02_company_year_uniqueness(self, df, table_name):
        duplicates = df[df.duplicated(subset=["company_id", "year"], keep=False)]

        for _, row in duplicates.iterrows():
            self.log(
                "DQ-02",
                "CRITICAL",
                f"Duplicate company-year in {table_name}",
                row["company_id"],
                row["year"],
            )

    # =====================================================
    # DQ-03: Foreign key integrity
    # =====================================================
    def check_dq03_foreign_key_integrity(self, companies_df, child_df, table_name):
        valid_ids = set(companies_df["id"])

        invalid_rows = child_df[~child_df["company_id"].isin(valid_ids)]

        for _, row in invalid_rows.iterrows():
            self.log(
                "DQ-03",
                "CRITICAL",
                f"Invalid company_id in {table_name}",
                row["company_id"],
            )

    # =====================================================
    # DQ-04: Balance Sheet check (Assets ≈ Liabilities)
    # =====================================================
    def check_dq04_balance_sheet(self, bs_df):
        for _, row in bs_df.iterrows():
            assets = row.get("total_assets", 0)
            liabilities = row.get("total_liabilities", 0)

            if assets and liabilities:
                diff_pct = abs(assets - liabilities) / max(assets, liabilities)

                if diff_pct > 0.01:  # 1% threshold
                    self.log(
                        "DQ-04",
                        "WARNING",
                        "Balance sheet not balanced",
                        row["company_id"],
                        row["year"],
                    )

    # =====================================================
    # DQ-05: Operating profit margin sanity
    # =====================================================
    def check_dq05_opm_cross_check(self, pnl_df):
        for _, row in pnl_df.iterrows():
            sales = row.get("sales", 0)
            op = row.get("operating_profit", 0)
            opm = row.get("opm_percentage", 0)

            if sales > 0:
                calc_opm = (op / sales) * 100
                if abs(calc_opm - opm) > 5:
                    self.log(
                        "DQ-05",
                        "WARNING",
                        "OPM mismatch",
                        row["company_id"],
                        row["year"],
                    )

    # =====================================================
    # DQ-06: Positive sales
    # =====================================================
    def check_dq06_positive_sales(self, pnl_df):
        bad = pnl_df[pnl_df["sales"] <= 0]

        for _, row in bad.iterrows():
            self.log(
                "DQ-06",
                "CRITICAL",
                "Non-positive sales",
                row["company_id"],
                row["year"],
            )

    # =====================================================
    # DQ-07: Net profit consistency (profit_before_tax >= net_profit)
    # =====================================================
    def check_dq07_profit_consistency(self, pnl_df):
        bad = pnl_df[pnl_df["net_profit"] > pnl_df["profit_before_tax"]]

        for _, row in bad.iterrows():
            self.log(
                "DQ-07",
                "WARNING",
                "Net profit greater than PBT",
                row["company_id"],
                row["year"],
            )

    # =====================================================
    # DQ-08: EPS sanity check (no extreme negative spikes)
    # =====================================================
    def check_dq08_eps(self, pnl_df):
        bad = pnl_df[pnl_df["eps"] < -1000]

        for _, row in bad.iterrows():
            self.log(
                "DQ-08", "WARNING", "Extreme EPS value", row["company_id"], row["year"]
            )

    # =====================================================
    # DQ-09: Dividend payout sanity
    # =====================================================
    def check_dq09_dividend(self, pnl_df):
        bad = pnl_df[pnl_df["dividend_payout"] > 100]

        for _, row in bad.iterrows():
            self.log(
                "DQ-09",
                "WARNING",
                "Invalid dividend payout",
                row["company_id"],
                row["year"],
            )

    # =====================================================
    # DQ-10: Cashflow net consistency
    # =====================================================
    def check_dq10_cashflow_balance(self, cf_df):
        bad = cf_df[
            cf_df["net_cash_flow"]
            != (
                cf_df["operating_activity"]
                + cf_df["investing_activity"]
                + cf_df["financing_activity"]
            )
        ]

        for _, row in bad.iterrows():
            self.log(
                "DQ-10", "WARNING", "Cashflow mismatch", row["company_id"], row["year"]
            )

    # =====================================================
    # DQ-11: Missing financial ratios
    # =====================================================
    def check_dq11_missing_ratios(self, ratios_df):
        bad = ratios_df.isnull().sum()

        for col, val in bad.items():
            if val > 0:
                self.log("DQ-11", "WARNING", f"Missing values in {col}")

    # =====================================================
    # DQ-12: Market cap sanity
    # =====================================================
    def check_dq12_market_cap(self, mc_df):
        bad = mc_df[mc_df["market_cap_crore"] <= 0]

        for _, row in bad.iterrows():
            self.log(
                "DQ-12", "WARNING", "Invalid market cap", row["company_id"], row["year"]
            )

    # =====================================================
    # DQ-13: ROE range check
    # =====================================================
    def check_dq13_roe(self, companies_df):
        bad = companies_df[
            (companies_df["roe_percentage"] < -100)
            | (companies_df["roe_percentage"] > 100)
        ]

        for _, row in bad.iterrows():
            self.log("DQ-13", "WARNING", "Extreme ROE value", row["id"])

    # =====================================================
    # DQ-14: Debt sanity check
    # =====================================================
    def check_dq14_debt(self, ratios_df):
        bad = ratios_df[ratios_df["total_debt_cr"] < 0]

        for _, row in bad.iterrows():
            self.log("DQ-14", "CRITICAL", "Negative debt value", row["company_id"])

    # =====================================================
    # DQ-15: Stock price sanity
    # =====================================================
    def check_dq15_stock_prices(self, stock_df):
        bad = stock_df[
            (stock_df["open_price"] <= 0)
            | (stock_df["high_price"] <= 0)
            | (stock_df["low_price"] <= 0)
        ]

        for _, row in bad.iterrows():
            self.log("DQ-15", "CRITICAL", "Invalid stock prices", row["company_id"])

    # =====================================================
    # DQ-16: Peer group integrity
    # =====================================================
    def check_dq16_peer_groups(self, peer_df, companies_df):
        valid_ids = set(companies_df["id"])

        bad = peer_df[~peer_df["company_id"].isin(valid_ids)]

        for _, row in bad.iterrows():
            self.log(
                "DQ-16", "CRITICAL", "Invalid peer group mapping", row["company_id"]
            )

    # =====================================================
    # SAVE RESULTS
    # =====================================================
    def save_results(self, output_path):
        pd.DataFrame(self.violations).to_csv(output_path, index=False)
