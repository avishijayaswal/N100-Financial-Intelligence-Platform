"""
Cluster Analysis & Financial Statistics Module

Sprint 6 - Day 37

Responsibilities
----------------
1. Profile KMeans clusters
2. Assign business-friendly cluster names
3. Generate KPI correlation heatmap
4. Detect sector-wise outliers
5. Generate portfolio statistics

Outputs
-------
output/cluster_labels.csv
output/outlier_report.csv
output/portfolio_stats.csv

reports/correlation_heatmap.png
"""

import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"
REPORTS_DIR = PROJECT_ROOT / "reports"

CLUSTER_FILE = OUTPUT_DIR / "cluster_labels.csv"

OUTLIER_FILE = OUTPUT_DIR / "outlier_report.csv"

PORTFOLIO_STATS_FILE = OUTPUT_DIR / "portfolio_stats.csv"

CORRELATION_FILE = REPORTS_DIR / "correlation_heatmap.png"


OUTPUT_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)


warnings.filterwarnings("ignore")


# ============================================================
# KPI CONFIGURATION
# ============================================================


# Used for correlation analysis,
# outlier detection and portfolio statistics

ANALYSIS_KPIS = [
    "return_on_equity_pct",
    "operating_profit_margin_pct",
    "net_profit_margin_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "earnings_per_share",
    "composite_quality_score",
]


# Original clustering features

CLUSTER_FEATURES = [
    "return_on_equity_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
]


# ============================================================
# DATA LOADING
# ============================================================


def load_company_snapshot():
    """
    Load latest financial company snapshot.
    """

    try:
        from src.analytics.clustering import load_latest_company_data

        df = load_latest_company_data()

        return df

    except Exception as exc:
        raise RuntimeError(f"Unable to load company snapshot: {exc}")


# ============================================================
# CLUSTER PROFILE FUNCTIONS
# ============================================================


def calculate_cluster_profiles(df):
    """
    Calculate mean and median values for every cluster.
    """

    profile_features = CLUSTER_FEATURES.copy()

    available = [col for col in profile_features if col in df.columns]

    mean_profile = df.groupby("cluster_id")[available].mean().round(2)

    median_profile = df.groupby("cluster_id")[available].median().round(2)

    return mean_profile, median_profile


def display_cluster_profiles(mean_profile, median_profile):
    """
    Print cluster statistics.
    """

    print("\n")
    print("=" * 70)
    print("CLUSTER MEAN PROFILE")
    print("=" * 70)

    print(mean_profile)

    print("\n")
    print("=" * 70)
    print("CLUSTER MEDIAN PROFILE")
    print("=" * 70)

    print(median_profile)


# ============================================================
# CLUSTER NAME RULE ENGINE
# ============================================================


def assign_cluster_name(profile):
    """
    Assign descriptive business names based
    on financial characteristics.
    """

    roe = profile.get("return_on_equity_pct", 0)

    growth = profile.get("revenue_cagr_5yr", 0)

    _fcf = profile.get("fcf_cagr_5yr", 0)

    debt = profile.get("debt_to_equity", 0)

    margin = profile.get("operating_profit_margin_pct", 0)

    # Extremely high ROE usually indicates
    # special situations / unusual equity base

    if roe > 100:
        return "Special Situations"

    # High growth + strong profitability

    elif growth >= 15 and margin >= 20 and debt < 1.5:
        return "Growth Compounders"

    # Low debt + stable profitability

    elif debt <= 0.5 and roe >= 18 and margin >= 35:
        return "Cash Flow Champions"

    elif debt <= 0.5 and roe >= 12 and growth < 12:
        return "Defensive Quality Leaders"

    # High leverage companies

    elif debt >= 3:
        return "Leveraged Cyclicals"

    # Strong margins and cash generation

    elif margin >= 35 and debt < 1:
        return "Cash Flow Champions"

    else:
        return "Value Opportunities"


def generate_cluster_names(df, mean_profile):
    """
    Generate names for all clusters.
    """

    cluster_names = {}

    for cluster_id, row in mean_profile.iterrows():

        name = assign_cluster_name(row)

        cluster_names[cluster_id] = name

    df["cluster_name"] = df["cluster_id"].map(cluster_names)

    return df, cluster_names


# ============================================================
# CLUSTER LABEL LOADING
# ============================================================


def load_cluster_labels():
    """
    Load existing KMeans cluster assignments.
    """

    if not CLUSTER_FILE.exists():

        raise FileNotFoundError(f"Cluster file not found: {CLUSTER_FILE}")

    df = pd.read_csv(CLUSTER_FILE)

    required_columns = [
        "company_id",
        "cluster_id",
        "distance_from_centroid",
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:

        raise ValueError(f"Missing columns in cluster file: {missing}")

    return df


# ============================================================
# MERGE CLUSTER DATA WITH FINANCIAL DATA
# ============================================================


def prepare_cluster_dataframe(snapshot):
    """
    Merge latest financial snapshot
    with cluster assignments.
    """

    cluster_df = load_cluster_labels()

    merged = cluster_df.merge(snapshot, on="company_id", how="left")

    missing_companies = merged["company_name"].isna().sum()

    if missing_companies:

        print(f"Warning: {missing_companies} " "companies missing after merge")

    return merged


# ============================================================
# UPDATE CLUSTER LABEL FILE
# ============================================================


def update_cluster_labels(cluster_df):
    """
    Save cluster assignments with
    descriptive business names.
    """

    output_columns = [
        "company_id",
        "cluster_id",
        "cluster_name",
        "distance_from_centroid",
    ]

    final_df = cluster_df[output_columns].copy()

    final_df.to_csv(CLUSTER_FILE, index=False)

    print("\nCluster labels updated:")

    print(CLUSTER_FILE)


# ============================================================
# CORRELATION HEATMAP
# ============================================================


def generate_correlation_heatmap(df):
    """
    Generate Pearson correlation heatmap
    for selected financial KPIs.
    """

    available_kpis = [col for col in ANALYSIS_KPIS if col in df.columns]

    correlation_df = df[available_kpis].corr(method="pearson")

    plt.figure(figsize=(14, 10))

    sns.heatmap(correlation_df, annot=True, fmt=".2f", cmap="coolwarm", linewidths=0.5)

    plt.title("Pearson Correlation Matrix - Financial KPIs")

    plt.tight_layout()

    plt.savefig(CORRELATION_FILE, dpi=300, bbox_inches="tight")

    plt.close()

    print("\nCorrelation heatmap saved:")

    print(CORRELATION_FILE)


# ============================================================
# DAY 37 CLUSTER PROFILING PIPELINE
# ============================================================


def run_cluster_profiling():
    """
    Execute cluster profiling workflow.
    """

    print("\n")
    print("=" * 70)
    print("DAY 37 - CLUSTER PROFILING")
    print("=" * 70)

    print("\nLoading company snapshot...")

    snapshot = load_company_snapshot()

    print(f"Companies loaded: {len(snapshot)}")

    print("\nLoading cluster assignments...")

    cluster_df = prepare_cluster_dataframe(snapshot)

    print(f"Cluster records: {len(cluster_df)}")

    print("\nCalculating cluster profiles...")

    mean_profile, median_profile = calculate_cluster_profiles(cluster_df)

    display_cluster_profiles(mean_profile, median_profile)

    print("\nAssigning cluster names...")

    cluster_df, cluster_names = generate_cluster_names(cluster_df, mean_profile)

    print("\nCluster Names:")

    for cid, name in cluster_names.items():

        print(f"Cluster {cid}: {name}")

    update_cluster_labels(cluster_df)

    print("\nGenerating correlation heatmap...")

    generate_correlation_heatmap(cluster_df)

    return cluster_df


# ============================================================
# OUTLIER DETECTION
# ============================================================


OUTLIER_KPIS = [
    "return_on_equity_pct",
    "operating_profit_margin_pct",
    "net_profit_margin_pct",
    "debt_to_equity",
    "interest_coverage",
    "asset_turnover",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "composite_quality_score",
]


def calculate_sector_zscores(df):
    """
    Calculate Z-score of KPIs within
    each broad sector.
    """

    result = df.copy()

    available_metrics = [col for col in OUTLIER_KPIS if col in result.columns]

    zscore_columns = []

    for metric in available_metrics:

        z_col = f"{metric}_zscore"

        result[z_col] = result.groupby("broad_sector")[metric].transform(
            lambda x: (x - x.mean()) / (x.std()) if x.std() != 0 else 0
        )

        zscore_columns.append(z_col)

    return result, zscore_columns


def classify_outlier_severity(z_score):
    """
    Assign severity based on
    absolute Z-score.
    """

    value = abs(z_score)

    if value >= 4:

        return "Critical"

    elif value >= 3:

        return "High"

    else:

        return "Normal"


def generate_outlier_report(df):
    """
    Detect companies with
    sector-wise Z-score > 3.
    """

    print("\n")
    print("=" * 70)
    print("OUTLIER DETECTION")
    print("=" * 70)

    scored_df, z_columns = calculate_sector_zscores(df)

    outliers = []

    for _, row in scored_df.iterrows():

        for z_col in z_columns:

            z_value = row[z_col]

            if pd.isna(z_value):

                continue

            if abs(z_value) > 3:

                metric = z_col.replace("_zscore", "")

                outliers.append(
                    {
                        "company_id": row["company_id"],
                        "company_name": row.get("company_name", None),
                        "broad_sector": row.get("broad_sector", None),
                        "metric": metric,
                        "value": row.get(metric, None),
                        "z_score": round(float(z_value), 3),
                        "severity": classify_outlier_severity(z_value),
                    }
                )

    outlier_df = pd.DataFrame(outliers)

    if outlier_df.empty:

        print("No significant outliers detected.")

        # Keep required columns
        outlier_df = pd.DataFrame(
            columns=[
                "company_id",
                "company_name",
                "broad_sector",
                "metric",
                "value",
                "z_score",
                "severity",
            ]
        )

    outlier_df.to_csv(OUTLIER_FILE, index=False)

    print("\nOutlier report saved:")

    print(OUTLIER_FILE)

    print(f"Outliers detected: {len(outlier_df)}")

    return outlier_df


# ============================================================
# PORTFOLIO STATISTICS
# ============================================================


def generate_portfolio_statistics(df):
    """
    Generate portfolio-wide KPI statistics.

    Statistics generated:
    - P10
    - P25
    - P50
    - P75
    - P90
    - Mean
    - Standard Deviation
    """

    print("\n")
    print("=" * 70)
    print("PORTFOLIO STATISTICS")
    print("=" * 70)

    available_kpis = [col for col in ANALYSIS_KPIS if col in df.columns]

    statistics = []

    for metric in available_kpis:

        series = pd.to_numeric(df[metric], errors="coerce").dropna()

        if series.empty:

            continue

        statistics.append(
            {
                "kpi": metric,
                "P10": round(series.quantile(0.10), 2),
                "P25": round(series.quantile(0.25), 2),
                "P50": round(series.quantile(0.50), 2),
                "P75": round(series.quantile(0.75), 2),
                "P90": round(series.quantile(0.90), 2),
                "Mean": round(series.mean(), 2),
                "Std": round(series.std(), 2),
                "Company_Count": int(series.count()),
            }
        )

    stats_df = pd.DataFrame(statistics)

    stats_df.to_csv(PORTFOLIO_STATS_FILE, index=False)

    print("\nPortfolio statistics saved:")

    print(PORTFOLIO_STATS_FILE)

    print(f"KPIs analysed: {len(stats_df)}")

    return stats_df


# ============================================================
# FINAL VALIDATION
# ============================================================


def validate_outputs():
    """
    Verify that all Day 37 deliverables
    were successfully created.
    """

    print("\n")
    print("=" * 70)
    print("VALIDATING DAY 37 OUTPUTS")
    print("=" * 70)

    required_files = [
        CLUSTER_FILE,
        CORRELATION_FILE,
        OUTLIER_FILE,
        PORTFOLIO_STATS_FILE,
    ]

    validation_results = {}

    for file in required_files:

        exists = file.exists()

        validation_results[str(file.name)] = exists

        status = "FOUND" if exists else "MISSING"

        print(f"{file.name:<35} : {status}")

    return validation_results


# ============================================================
# MAIN EXECUTION PIPELINE
# ============================================================


def main():
    """
    Execute complete Day 37 analysis pipeline.
    """

    print("\n")
    print("#" * 70)
    print("N100 FINANCIAL INTELLIGENCE PLATFORM")
    print("SPRINT 6 - DAY 37")
    print("CLUSTER PROFILING & STATISTICS")
    print("#" * 70)

    # --------------------------------------------------------
    # STEP 1
    # Cluster profiling
    # --------------------------------------------------------

    cluster_df = run_cluster_profiling()

    # --------------------------------------------------------
    # STEP 2
    # Outlier detection
    # --------------------------------------------------------

    generate_outlier_report(cluster_df)

    # --------------------------------------------------------
    # STEP 3
    # Portfolio statistics
    # --------------------------------------------------------

    generate_portfolio_statistics(cluster_df)

    # --------------------------------------------------------
    # STEP 4
    # Validate outputs
    # --------------------------------------------------------

    results = validate_outputs()

    print("\n")
    print("=" * 70)
    print("DAY 37 COMPLETED SUCCESSFULLY")
    print("=" * 70)

    print("\nGenerated Deliverables:")

    for filename, status in results.items():

        icon = "✓" if status else "✗"

        print(f"{icon} {filename}")

    print("\n")


# ============================================================
# SCRIPT ENTRY POINT
# ============================================================


if __name__ == "__main__":

    main()
