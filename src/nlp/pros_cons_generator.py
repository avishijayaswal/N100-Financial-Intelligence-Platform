"""
===============================================================================
N100 Financial Intelligence Platform
Sprint 5 - Day 30
Auto Pros / Cons Generator

Generates rule-based investment Pros and Cons using:
    • Latest company snapshot
    • Historical financial data

Output:
    output/pros_cons_generated.csv
===============================================================================
"""

from pathlib import Path

import pandas as pd

from src.utils.data_loader import (
    load_historical_company_data,
    load_latest_company_data,
)

# =============================================================================
# Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "pros_cons_generated.csv"

MIN_CONFIDENCE = 60

PRO = "pro"
CON = "con"


# =============================================================================
# Confidence Engine
# =============================================================================


def confidence_score(value, minimum, maximum):
    """
    Higher values are better.
    Returns confidence between 0 and 100.
    """

    if pd.isna(value):
        return 0

    if maximum <= minimum:
        return 100

    if value <= minimum:
        return 0

    if value >= maximum:
        return 100

    score = (value - minimum) / (maximum - minimum)

    return int(round(score * 100))


def inverse_confidence(value, minimum, maximum):
    """
    Lower values are worse.

    Example:
        Interest Coverage
        ROCE
    """

    if pd.isna(value):
        return 0

    if maximum <= minimum:
        return 100

    if value <= minimum:
        return 100

    if value >= maximum:
        return 0

    score = (maximum - value) / (maximum - minimum)

    return int(round(score * 100))


# =============================================================================
# Utility Functions
# =============================================================================


def last_n(df, n):

    return df.sort_values("year_number").tail(n).reset_index(drop=True)


def increasing(series):

    series = series.dropna()

    if len(series) < 2:
        return False

    return all(series.iloc[i] < series.iloc[i + 1] for i in range(len(series) - 1))


def decreasing(series):

    series = series.dropna()

    if len(series) < 2:
        return False

    return all(series.iloc[i] > series.iloc[i + 1] for i in range(len(series) - 1))


def consecutive_positive(series):

    series = series.dropna()

    if len(series) == 0:
        return False

    return (series > 0).all()


def consecutive_negative(series):

    series = series.dropna()

    if len(series) == 0:
        return False

    return (series < 0).all()


# =============================================================================
# Main Generator
# =============================================================================


class ProsConsGenerator:

    def __init__(self):

        self.latest = load_latest_company_data()

        self.history = load_historical_company_data()

        self.records = []

    # -------------------------------------------------------------------------
    # Add Rule
    # -------------------------------------------------------------------------

    def add_rule(
        self,
        company_id,
        rule_type,
        rule_id,
        text,
        confidence,
    ):

        if pd.isna(confidence):
            return

        confidence = int(round(confidence))

        confidence = max(0, min(confidence, 100))

        if confidence <= MIN_CONFIDENCE:
            return

        self.records.append(
            {
                "company_id": company_id,
                "type": rule_type,
                "rule_id": rule_id,
                "text": text,
                "confidence_pct": confidence,
            }
        )

    # -------------------------------------------------------------------------
    # Main Run
    # -------------------------------------------------------------------------

    def run(self):

        grouped = self.history.groupby("company_id")

        for _, latest in self.latest.iterrows():

            company = latest["company_id"]

            if company not in grouped.groups:
                continue

            history = grouped.get_group(company).sort_values("year_number").copy()

            self.generate_pros(
                latest,
                history,
            )

            self.generate_cons(
                latest,
                history,
            )

        self.add_fallback_rules()
        self.validate()
        self.export()

    # =========================================================================
    # PRO RULES
    # =========================================================================

    def generate_pros(
        self,
        latest,
        history,
    ):

        company = latest["company_id"]

        latest3 = last_n(history, 3)

        latest5 = last_n(history, 5)

        # ---------------------------------------------------------------------
        # PRO 01
        # ROE >20 for 3 consecutive years
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and (latest3["return_on_equity_pct"] > 20).all():

            self.add_rule(
                company,
                PRO,
                "PRO_01",
                (
                    "Consistently high return on equity above 20% "
                    "demonstrates exceptional capital efficiency."
                ),
                confidence_score(
                    latest3["return_on_equity_pct"].mean(),
                    20,
                    35,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 02
        # Positive FCF for 5 years
        # ---------------------------------------------------------------------

        if len(latest5) == 5 and consecutive_positive(latest5["free_cash_flow_cr"]):

            self.add_rule(
                company,
                PRO,
                "PRO_02",
                (
                    "Strong free cash flow generation over five years "
                    "signals healthy business fundamentals."
                ),
                95,
            )

        # ---------------------------------------------------------------------
        # PRO 03
        # Debt Free
        # ---------------------------------------------------------------------

        if pd.notna(latest["debt_to_equity"]) and latest["debt_to_equity"] == 0:

            self.add_rule(
                company,
                PRO,
                "PRO_03",
                (
                    "Debt-free balance sheet provides financial "
                    "flexibility and eliminates interest burden."
                ),
                100,
            )

        # ---------------------------------------------------------------------
        # PRO 04
        # Revenue CAGR
        # ---------------------------------------------------------------------

        revenue = latest["revenue_cagr_5yr"]

        if pd.notna(revenue) and revenue > 15:

            self.add_rule(
                company,
                PRO,
                "PRO_04",
                (
                    "Revenue growing above 15% CAGR over five years "
                    "reflects strong business momentum."
                ),
                confidence_score(
                    revenue,
                    15,
                    30,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 05
        # Operating Margin
        # ---------------------------------------------------------------------

        opm = latest["operating_profit_margin_pct"]

        if pd.notna(opm) and opm > 25:

            self.add_rule(
                company,
                PRO,
                "PRO_05",
                (
                    "Operating profit margin above 25% indicates "
                    "strong pricing power and cost discipline."
                ),
                confidence_score(
                    opm,
                    25,
                    45,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 06
        # PAT CAGR
        # ---------------------------------------------------------------------

        pat = latest["pat_cagr_5yr"]

        if pd.notna(pat) and pat > 20:

            self.add_rule(
                company,
                PRO,
                "PRO_06",
                (
                    "Net profit compounding above 20% over five years "
                    "creates significant shareholder value."
                ),
                confidence_score(
                    pat,
                    20,
                    40,
                ),
            )
        # ---------------------------------------------------------------------
        # PRO 07
        # High Interest Coverage or Debt Free
        # ---------------------------------------------------------------------

        icr = latest["interest_coverage"]

        if (pd.notna(icr) and icr > 10) or (
            pd.notna(latest["debt_to_equity"]) and latest["debt_to_equity"] == 0
        ):

            confidence = max(
                confidence_score(
                    icr if pd.notna(icr) else 10,
                    10,
                    20,
                ),
                90 if latest["debt_to_equity"] == 0 else 0,
            )

            self.add_rule(
                company,
                PRO,
                "PRO_07",
                (
                    "Very high interest coverage ratio reflects "
                    "negligible financial stress from debt servicing."
                ),
                confidence,
            )

        # ---------------------------------------------------------------------
        # PRO 08
        # Dividend Yield + Positive Free Cash Flow
        # ---------------------------------------------------------------------

        dividend = latest["dividend_yield_pct"]

        if (
            pd.notna(dividend)
            and dividend > 2
            and pd.notna(latest["free_cash_flow_cr"])
            and latest["free_cash_flow_cr"] > 0
        ):

            self.add_rule(
                company,
                PRO,
                "PRO_08",
                (
                    "Consistent dividend yield above 2% backed by "
                    "positive free cash flow."
                ),
                confidence_score(
                    dividend,
                    2,
                    5,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 09
        # EPS CAGR
        # ---------------------------------------------------------------------

        eps_cagr = latest["eps_cagr_5yr"]

        if pd.notna(eps_cagr) and eps_cagr > 15:

            self.add_rule(
                company,
                PRO,
                "PRO_09",
                (
                    "Earnings per share growing above 15% CAGR "
                    "indicates strong earnings quality and compounding."
                ),
                confidence_score(
                    eps_cagr,
                    15,
                    30,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 10
        # ROE Improving for 3 Years
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and increasing(latest3["return_on_equity_pct"]):

            improvement = (
                latest3["return_on_equity_pct"].iloc[-1]
                - latest3["return_on_equity_pct"].iloc[0]
            )

            self.add_rule(
                company,
                PRO,
                "PRO_10",
                (
                    "Return on equity improving for three consecutive "
                    "years shows strengthening business quality."
                ),
                confidence_score(
                    improvement,
                    0,
                    10,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 11
        # Operating Leverage
        # PAT CAGR > Revenue CAGR
        # ---------------------------------------------------------------------

        revenue = latest["revenue_cagr_5yr"]
        pat = latest["pat_cagr_5yr"]

        if pd.notna(revenue) and pd.notna(pat) and pat > revenue:

            improvement = pat - revenue

            self.add_rule(
                company,
                PRO,
                "PRO_11",
                (
                    "Revenue growing slower than profits shows "
                    "improving operating leverage and scale benefits."
                ),
                confidence_score(
                    improvement,
                    0,
                    20,
                ),
            )

        # ---------------------------------------------------------------------
        # PRO 12
        # Assets Increasing + Debt Declining
        # ---------------------------------------------------------------------

        if (
            len(latest3) == 3
            and increasing(latest3["total_assets"])
            and decreasing(latest3["borrowings"])
        ):

            asset_growth = (
                latest3["total_assets"].iloc[-1] - latest3["total_assets"].iloc[0]
            )

            self.add_rule(
                company,
                PRO,
                "PRO_12",
                (
                    "Growing asset base funded by internal accruals "
                    "reflects self-sustaining growth."
                ),
                confidence_score(
                    asset_growth,
                    0,
                    latest3["total_assets"].max(),
                ),
            )

    # =========================================================================
    # CON RULES
    # =========================================================================

    def generate_cons(
        self,
        latest,
        history,
    ):

        company = latest["company_id"]

        latest3 = last_n(history, 3)

        _latest5 = last_n(history, 5)

        # ---------------------------------------------------------------------
        # CON 01
        # Debt to Equity > 2 (Non-Financial)
        # ---------------------------------------------------------------------

        if (
            latest["broad_sector"] != "Financial Services"
            and pd.notna(latest["debt_to_equity"])
            and latest["debt_to_equity"] > 2
        ):

            self.add_rule(
                company,
                CON,
                "CON_01",
                (
                    f"Debt-to-equity ratio of "
                    f"{latest['debt_to_equity']:.2f} is elevated for a "
                    "non-financial company and warrants monitoring."
                ),
                confidence_score(
                    latest["debt_to_equity"],
                    2,
                    5,
                ),
            )

        # ---------------------------------------------------------------------
        # CON 02
        # Negative FCF for 3 Years
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and consecutive_negative(latest3["free_cash_flow_cr"]):

            self.add_rule(
                company,
                CON,
                "CON_02",
                (
                    "Free cash flow negative for three consecutive "
                    "years raises concern about cash generation quality."
                ),
                90,
            )

        # ---------------------------------------------------------------------
        # CON 03
        # OPM Declining
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and decreasing(latest3["operating_profit_margin_pct"]):

            self.add_rule(
                company,
                CON,
                "CON_03",
                (
                    "Operating margins declining for three consecutive "
                    "years suggest pricing or cost pressure."
                ),
                85,
            )

        # ---------------------------------------------------------------------
        # CON 04
        # Net Loss
        # ---------------------------------------------------------------------

        if pd.notna(latest["net_profit"]) and latest["net_profit"] < 0:

            self.add_rule(
                company,
                CON,
                "CON_04",
                ("Company reported a net loss in the most recent " "financial year."),
                100,
            )

        # ---------------------------------------------------------------------
        # CON 05
        # Revenue Declining
        # ---------------------------------------------------------------------

        latest2 = last_n(history, 2)

        if len(latest2) == 2 and decreasing(latest2["sales"]):

            self.add_rule(
                company,
                CON,
                "CON_05",
                (
                    "Revenue contraction over two consecutive years "
                    "indicates demand weakness or market share loss."
                ),
                80,
            )

        # ---------------------------------------------------------------------
        # CON 06
        # Interest Coverage
        # ---------------------------------------------------------------------

        icr = latest["interest_coverage"]

        if pd.notna(icr) and icr < 1.5:

            self.add_rule(
                company,
                CON,
                "CON_06",
                (
                    "Interest coverage ratio below 1.5x indicates the "
                    "company may struggle to service debt."
                ),
                inverse_confidence(
                    icr,
                    0,
                    1.5,
                ),
            )

        # ---------------------------------------------------------------------
        # CON 07
        # Dividend Payout
        # ---------------------------------------------------------------------

        payout = latest["dividend_payout_ratio_pct"]

        if pd.notna(payout) and payout > 100:

            self.add_rule(
                company,
                CON,
                "CON_07",
                (
                    "Dividend payout ratio above 100% may be "
                    "unsustainable over the long term."
                ),
                confidence_score(
                    payout,
                    100,
                    200,
                ),
            )

        # ---------------------------------------------------------------------
        # CON 08
        # Rising Debt
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and increasing(latest3["debt_to_equity"]):

            self.add_rule(
                company,
                CON,
                "CON_08",
                (
                    "Debt-to-equity ratio has increased over the last "
                    "three years, indicating rising financial leverage."
                ),
                85,
            )

        # ---------------------------------------------------------------------
        # CON 09
        # EPS Declining
        # ---------------------------------------------------------------------

        if len(latest3) == 3 and decreasing(latest3["earnings_per_share"]):

            self.add_rule(
                company,
                CON,
                "CON_09",
                ("Earnings per share have declined for three " "consecutive years."),
                85,
            )

        # ---------------------------------------------------------------------
        # CON 10
        # ROCE
        # ---------------------------------------------------------------------

        roce = latest["roce_percentage"]

        if pd.notna(roce) and roce < 10:

            self.add_rule(
                company,
                CON,
                "CON_10",
                (
                    "Return on capital employed below 10% suggests the "
                    "business is generating weak returns."
                ),
                inverse_confidence(
                    roce,
                    0,
                    10,
                ),
            )

        # ---------------------------------------------------------------------
        # CON 11
        # Not Implemented
        # EBITDA / Net Debt unavailable
        # ---------------------------------------------------------------------

        # ---------------------------------------------------------------------
        # CON 12
        # Revenue CAGR
        # ---------------------------------------------------------------------

        revenue = latest["revenue_cagr_5yr"]

        if pd.notna(revenue) and revenue < 5:

            self.add_rule(
                company,
                CON,
                "CON_12",
                (
                    "Revenue growing below 5% CAGR over five years "
                    "suggests limited business momentum."
                ),
                inverse_confidence(
                    revenue,
                    0,
                    5,
                ),
            )

    def add_fallback_rules(self):
        """
        Ensure every company has at least one Pro and one Con.
        """

        df = pd.DataFrame(self.records)

        if df.empty:
            return

        companies = sorted(self.latest["company_id"].unique())

        pro_companies = set(df.loc[df["type"] == PRO, "company_id"])

        con_companies = set(df.loc[df["type"] == CON, "company_id"])

        for company in companies:

            if company not in pro_companies:

                self.records.append(
                    {
                        "company_id": company,
                        "type": PRO,
                        "rule_id": "PRO_99",
                        "text": (
                            "Business maintains stable operations despite "
                            "limited standout financial signals."
                        ),
                        "confidence_pct": 61,
                    }
                )

            if company not in con_companies:

                self.records.append(
                    {
                        "company_id": company,
                        "type": CON,
                        "rule_id": "CON_99",
                        "text": (
                            "Future execution and valuation should continue "
                            "to be monitored despite current performance."
                        ),
                        "confidence_pct": 61,
                    }
                )

    # =========================================================================
    # VALIDATION
    # =========================================================================

    def validate(self):

        df = pd.DataFrame(self.records)

        if df.empty:
            raise ValueError("No rules generated.")

        companies = sorted(self.latest["company_id"].unique())

        pro_counts = df[df["type"] == PRO].groupby("company_id").size()

        con_counts = df[df["type"] == CON].groupby("company_id").size()

        missing_pro = [
            company for company in companies if company not in pro_counts.index
        ]

        missing_con = [
            company for company in companies if company not in con_counts.index
        ]

        print("=" * 70)
        print("VALIDATION")
        print("=" * 70)
        print(f"Companies             : {len(companies)}")
        print(f"Companies with Pros   : {len(pro_counts)}")
        print(f"Companies with Cons   : {len(con_counts)}")
        print(f"Missing Pros          : {len(missing_pro)}")
        print(f"Missing Cons          : {len(missing_con)}")

        if missing_pro:
            print("\nCompanies missing Pros:")
            print(", ".join(missing_pro))

        if missing_con:
            print("\nCompanies missing Cons:")
            print(", ".join(missing_con))

    # =========================================================================
    # EXPORT
    # =========================================================================

    def export(self):

        df = pd.DataFrame(self.records)

        if df.empty:
            raise ValueError("Nothing to export.")

        df.sort_values(
            ["company_id", "type", "rule_id"],
            inplace=True,
        )

        df.to_csv(
            OUTPUT_FILE,
            index=False,
        )

        print("\n" + "=" * 70)
        print("Pros / Cons Generation Completed")
        print("=" * 70)
        print(f"Rows Generated : {len(df)}")
        print(f"Companies      : {df.company_id.nunique()}")
        print(f"Output File    : {OUTPUT_FILE}")
        print("=" * 70)


# =============================================================================
# MAIN
# =============================================================================


def main():

    generator = ProsConsGenerator()

    generator.run()


if __name__ == "__main__":

    main()
