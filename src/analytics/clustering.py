from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src.utils.data_loader import load_latest_company_data

# =============================================================================
# Project Paths
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "output"
REPORT_DIR = PROJECT_ROOT / "reports"

CASHFLOW_FILE = OUTPUT_DIR / "cashflow_intelligence.xlsx"
CLUSTER_OUTPUT_FILE = OUTPUT_DIR / "cluster_labels.csv"
ELBOW_PLOT_FILE = REPORT_DIR / "elbow_plot.png"


# =============================================================================
# Clustering Configuration
# =============================================================================

N_CLUSTERS = 5

RANDOM_STATE = 42

FEATURE_COLUMNS = [
    "return_on_equity_pct",
    "debt_to_equity",
    "revenue_cagr_5yr",
    "fcf_cagr_5yr",
    "operating_profit_margin_pct",
]


# =============================================================================
# Utility Functions
# =============================================================================


def ensure_directories() -> None:
    """
    Create output directories if required.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )


# =============================================================================
# Load Data
# =============================================================================


def load_clustering_dataset() -> pd.DataFrame:
    """
    Load latest company snapshot and merge Cashflow Intelligence output.
    """

    latest_snapshot = load_latest_company_data()

    cashflow = pd.read_excel(CASHFLOW_FILE)

    dataframe = latest_snapshot.merge(
        cashflow[
            [
                "company_id",
                "fcf_cagr_5yr",
            ]
        ],
        on="company_id",
        how="left",
    )

    return dataframe


# =============================================================================
# Missing Value Imputation
# =============================================================================


def impute_sector_medians(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Impute missing feature values using the median
    of each broad sector.

    Remaining missing values are filled using
    the overall dataset median.
    """

    dataframe = dataframe.copy()

    for column in FEATURE_COLUMNS:

        dataframe[column] = dataframe.groupby("broad_sector")[column].transform(
            lambda x: x.fillna(x.median())
        )

        dataframe[column] = dataframe[column].fillna(dataframe[column].median())

    return dataframe


# =============================================================================
# Winsorization
# =============================================================================


def winsorize_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Clip extreme values of each feature using the
    5th and 95th percentiles.

    This reduces the influence of outliers on KMeans
    while preserving every company.
    """

    dataframe = dataframe.copy()

    for column in FEATURE_COLUMNS:

        lower = dataframe[column].quantile(0.05)

        upper = dataframe[column].quantile(0.95)

        dataframe[column] = dataframe[column].clip(
            lower=lower,
            upper=upper,
        )

    return dataframe


# =============================================================================
# Standardisation
# =============================================================================


def prepare_feature_matrix(
    dataframe: pd.DataFrame,
):
    """
    Prepare scaled feature matrix.
    """

    scaler = StandardScaler()

    scaled_features = scaler.fit_transform(dataframe[FEATURE_COLUMNS])

    return scaled_features, scaler


# =============================================================================
# Elbow Plot
# =============================================================================


def generate_elbow_plot(
    feature_matrix: np.ndarray,
) -> None:
    """
    Generate inertia-vs-k elbow curve.
    """

    inertias = []

    cluster_range = range(2, 11)

    for k in cluster_range:

        model = KMeans(
            n_clusters=k,
            random_state=RANDOM_STATE,
            n_init="auto",
        )

        model.fit(feature_matrix)

        inertias.append(model.inertia_)

    plt.figure(figsize=(8, 5))

    plt.plot(
        cluster_range,
        inertias,
        marker="o",
        linewidth=2,
    )

    plt.title("KMeans Elbow Plot")

    plt.xlabel("Number of Clusters (k)")

    plt.ylabel("Inertia")

    plt.grid(True)

    plt.tight_layout()

    plt.savefig(
        ELBOW_PLOT_FILE,
        dpi=300,
    )

    plt.close()


# =============================================================================
# Cluster Naming
# =============================================================================


def assign_cluster_names() -> dict:
    """
    Return default cluster names.

    Descriptive business names will be assigned
    during Day 37 after cluster profiling.
    """

    return {
        0: "Cluster 0",
        1: "Cluster 1",
        2: "Cluster 2",
        3: "Cluster 3",
        4: "Cluster 4",
    }


# =============================================================================
# KMeans Clustering
# =============================================================================


def perform_clustering(
    feature_matrix: np.ndarray,
):
    """
    Train the KMeans model.
    """

    model = KMeans(
        n_clusters=N_CLUSTERS,
        random_state=RANDOM_STATE,
        n_init="auto",
    )

    cluster_ids = model.fit_predict(feature_matrix)

    return (
        model,
        cluster_ids,
    )


# =============================================================================
# Distance From Centroid
# =============================================================================


def calculate_centroid_distance(
    feature_matrix: np.ndarray,
    model: KMeans,
    cluster_ids: np.ndarray,
) -> np.ndarray:
    """
    Calculate Euclidean distance of each company
    from its assigned cluster centroid.
    """

    distances = np.zeros(len(feature_matrix))

    for index in range(len(feature_matrix)):

        centroid = model.cluster_centers_[cluster_ids[index]]

        distances[index] = np.linalg.norm(feature_matrix[index] - centroid)

    return distances


# =============================================================================
# Cluster Profile
# =============================================================================


def build_cluster_profiles(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build mean and median profiles for every cluster.
    """

    mean_profile = dataframe.groupby("cluster_id")[FEATURE_COLUMNS].mean().round(2)

    median_profile = dataframe.groupby("cluster_id")[FEATURE_COLUMNS].median().round(2)

    return mean_profile, median_profile


# =============================================================================
# Build Output Table
# =============================================================================


def build_cluster_output(
    dataframe: pd.DataFrame,
    distances: np.ndarray,
) -> pd.DataFrame:
    """
    Create final cluster output table.
    """

    cluster_names = assign_cluster_names()

    output = dataframe[
        [
            "company_id",
            "cluster_id",
        ]
    ].copy()

    output["cluster_name"] = output["cluster_id"].map(cluster_names)

    output["distance_from_centroid"] = distances.round(4)

    output = output.sort_values(
        by=[
            "cluster_id",
            "company_id",
        ]
    )

    output.reset_index(
        drop=True,
        inplace=True,
    )

    return output


# =============================================================================
# Save Results
# =============================================================================


def save_cluster_output(
    output: pd.DataFrame,
) -> None:
    """
    Save clustering output.
    """

    output.to_csv(
        CLUSTER_OUTPUT_FILE,
        index=False,
    )


# =============================================================================
# Summary
# =============================================================================


def print_summary(
    dataframe: pd.DataFrame,
    model: KMeans,
) -> None:
    """
    Print clustering summary.
    """

    print("\n" + "=" * 70)
    print("KMEANS CLUSTERING SUMMARY")
    print("=" * 70)

    print(f"Companies Clustered : {len(dataframe)}")

    print(f"Clusters            : {N_CLUSTERS}")

    print(f"Inertia             : {model.inertia_:.2f}")

    print("\nCluster Distribution\n")

    distribution = dataframe["cluster_id"].value_counts().sort_index()

    print(distribution)

    print("\nMean Cluster Profile\n")

    mean_profile, median_profile = build_cluster_profiles(dataframe)

    print(mean_profile)

    print("\nMedian Cluster Profile\n")

    print(median_profile)

    print("\nElbow Plot Saved To")

    print(ELBOW_PLOT_FILE)

    print("\nCluster Labels Saved To")

    print(CLUSTER_OUTPUT_FILE)


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    """
    Execute the KMeans clustering pipeline.
    """

    print("\n" + "=" * 70)
    print("N100 KMEANS CLUSTERING")
    print("=" * 70)

    ensure_directories()

    # -------------------------------------------------------------------------
    # Load Data
    # -------------------------------------------------------------------------

    print("\nLoading latest company snapshot...")

    dataframe = load_clustering_dataset()

    print(f"Companies Loaded : {len(dataframe)}")

    # -------------------------------------------------------------------------
    # Missing Value Imputation
    # -------------------------------------------------------------------------

    print("\nImputing missing values using sector medians...")

    dataframe = impute_sector_medians(
        dataframe,
    )

    # -------------------------------------------------------------------------
    # Standard Scaling
    # -------------------------------------------------------------------------

    print("\nWinsorizing extreme values...")

    dataframe = winsorize_features(
        dataframe,
    )

    print("\nScaling features...")

    feature_matrix, _scaler = prepare_feature_matrix(
        dataframe,
    )

    # -------------------------------------------------------------------------
    # Elbow Plot
    # -------------------------------------------------------------------------

    print("\nGenerating elbow plot...")

    generate_elbow_plot(
        feature_matrix,
    )

    # -------------------------------------------------------------------------
    # KMeans
    # -------------------------------------------------------------------------

    print("\nRunning KMeans clustering...")

    model, cluster_ids = perform_clustering(
        feature_matrix,
    )

    dataframe["cluster_id"] = cluster_ids

    # -------------------------------------------------------------------------
    # Distance From Centroid
    # -------------------------------------------------------------------------

    print("\nCalculating distance from centroids...")

    distances = calculate_centroid_distance(
        feature_matrix,
        model,
        cluster_ids,
    )

    # -------------------------------------------------------------------------
    # Cluster Output
    # -------------------------------------------------------------------------

    output = build_cluster_output(
        dataframe,
        distances,
    )

    save_cluster_output(
        output,
    )

    # -------------------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------------------

    print_summary(
        dataframe,
        model,
    )

    print("\nCompleted Successfully.")
    print("=" * 70)


# =============================================================================
# Entry Point
# =============================================================================

if __name__ == "__main__":
    main()
