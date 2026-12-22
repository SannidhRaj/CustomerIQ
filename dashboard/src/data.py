"""Data loading, existing ML clustering pipeline, filtering, and analytics helpers."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from src.config import (
    CAT_COLS,
    CHANNELS,
    PROCESSED_DATA_PATH,
    RAW_DATA_PATH,
    SEGMENT_COLORS,
    SEGMENT_NAMES,
)


@dataclass
class ModelBundle:
    """Loaded dataset, fitted preprocessing/clustering artifacts, and metadata."""

    df: pd.DataFrame
    raw_df: pd.DataFrame | None
    feature_columns: list[str]
    scaler: StandardScaler
    pca: PCA
    knn: KNeighborsClassifier
    names: dict[int, str]
    segment_order: list[str]
    color_map: dict[str, str]
    has_marital_status: bool
    has_dates: bool
    period_options: list[str]


def _load_raw_metadata(proc_df: pd.DataFrame) -> tuple[pd.DataFrame | None, pd.DataFrame]:
    """Attach Marital_Status and Dt_Customer strictly for UI filtering/display.

    The ML pipeline itself continues to train strictly on Data/processed_data.csv
    with zero column renaming or feature changes.
    """
    meta = pd.DataFrame(index=proc_df.index)
    if not RAW_DATA_PATH.exists():
        return None, meta

    try:
        raw_df = pd.read_csv(RAW_DATA_PATH)
        income_clean = raw_df["Income"].fillna(raw_df["Income"].median())
        age_clean = 2026 - raw_df["Year_Birth"]
        mask = (age_clean < 90) & (income_clean < 600_000)
        aligned = raw_df.loc[mask].reset_index(drop=True)

        if len(aligned) == len(proc_df):
            age_ok = (aligned["Year_Birth"].rsub(2026) - proc_df["Age"]).abs().max() <= 1
            spend_cols = [
                "MntWines",
                "MntFruits",
                "MntMeatProducts",
                "MntFishProducts",
                "MntSweetProducts",
                "MntGoldProds",
            ]
            if all(c in aligned.columns for c in spend_cols):
                spend_ok = (
                    aligned[spend_cols].sum(axis=1) - proc_df["Total_Spending"]
                ).abs().max() == 0
            else:
                spend_ok = True

            if age_ok and spend_ok:
                if "Marital_Status" in aligned.columns:
                    meta["Marital_Status"] = aligned["Marital_Status"].astype(str)
                if "Dt_Customer" in aligned.columns:
                    parsed = pd.to_datetime(
                        aligned["Dt_Customer"], format="%d-%m-%Y", errors="coerce"
                    )
                    if parsed.notna().any():
                        meta["Dt_Customer"] = parsed
        return raw_df, meta
    except Exception:
        return None, meta


@st.cache_resource(show_spinner="Loading CustomerIQ data and segmentation model...")
def load_bundle() -> ModelBundle:
    """Load processed data and run the exact existing CustomerIQ ML pipeline."""
    if not PROCESSED_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found at {PROCESSED_DATA_PATH}. "
            "Ensure Data/processed_data.csv exists."
        )

    df = pd.read_csv(PROCESSED_DATA_PATH)

    # Exact existing ML pipeline (unchanged)
    X = pd.get_dummies(df, columns=CAT_COLS, dtype=float)
    scaler = StandardScaler().fit(X)
    pca = PCA(n_components=3, random_state=42)
    Z = pca.fit_transform(scaler.transform(X))
    labels = AgglomerativeClustering(n_clusters=5, linkage="ward").fit_predict(Z)
    knn = KNeighborsClassifier(n_neighbors=15).fit(Z, labels)

    df["Cluster"] = labels
    df[["PC1", "PC2", "PC3"]] = Z
    df["Segment"] = df["Cluster"].map(SEGMENT_NAMES)

    # Optional non-modeling metadata from raw CSV for UI filters & period selector
    raw_df, meta = _load_raw_metadata(df)
    has_marital = "Marital_Status" in meta.columns
    has_dates = "Dt_Customer" in meta.columns
    if has_marital:
        df["Marital_Status"] = meta["Marital_Status"].values
    if has_dates:
        df["Dt_Customer"] = meta["Dt_Customer"].values

    period_options = ["All Time"]
    if has_dates:
        max_dt = df["Dt_Customer"].max()
        years = sorted(df["Dt_Customer"].dt.year.dropna().astype(int).unique(), reverse=True)
        period_options.extend([str(y) for y in years])
        if pd.notna(max_dt):
            period_options.extend(["Last 12 Months", "Last 6 Months"])

    segment_order = [SEGMENT_NAMES[c] for c in sorted(SEGMENT_NAMES)]
    color_map = dict(zip(segment_order, SEGMENT_COLORS))

    return ModelBundle(
        df=df,
        raw_df=raw_df,
        feature_columns=list(X.columns),
        scaler=scaler,
        pca=pca,
        knn=knn,
        names=dict(SEGMENT_NAMES),
        segment_order=segment_order,
        color_map=color_map,
        has_marital_status=has_marital,
        has_dates=has_dates,
        period_options=period_options,
    )


def apply_period_and_search(
    df: pd.DataFrame,
    period: str,
    search_query: str,
    has_dates: bool,
) -> pd.DataFrame:
    """Apply top-header period selector and global search query."""
    out = df

    if has_dates and period and period != "All Time":
        max_dt = df["Dt_Customer"].max()
        if period.isdigit():
            out = out[out["Dt_Customer"].dt.year == int(period)]
        elif period == "Last 12 Months" and pd.notna(max_dt):
            out = out[out["Dt_Customer"] >= (max_dt - pd.Timedelta(days=365))]
        elif period == "Last 6 Months" and pd.notna(max_dt):
            out = out[out["Dt_Customer"] >= (max_dt - pd.Timedelta(days=182))]

    q = (search_query or "").strip().lower()
    if q:
        search_cols = [
            c
            for c in ["Segment", "Education", "Living_With", "Marital_Status"]
            if c in out.columns
        ]
        mask = pd.Series(False, index=out.index)
        for col in search_cols:
            mask |= out[col].astype(str).str.lower().str.contains(q, na=False, regex=False)
        # Allow searching by cluster number (e.g. "0", "cluster 3")
        digits = "".join(ch for ch in q if ch.isdigit())
        if digits and (q == digits or "cluster" in q):
            mask |= out["Cluster"].astype(str) == digits
        out = out[mask]

    return out


def apply_filters(
    df: pd.DataFrame,
    *,
    age_range: tuple[int, int],
    income_range: tuple[float, float],
    spending_range: tuple[float, float],
    segments: list[str],
    response_filter: str,
    educations: list[str],
    marital_values: list[str],
    marital_col: str,
) -> pd.DataFrame:
    """Filter customer DataFrame dynamically across all filter controls."""
    mask = (
        df["Age"].between(age_range[0], age_range[1])
        & df["Income"].between(income_range[0], income_range[1])
        & df["Total_Spending"].between(spending_range[0], spending_range[1])
        & df["Segment"].isin(segments)
        & df["Education"].isin(educations)
        & df[marital_col].isin(marital_values)
    )
    if response_filter == "Accepted":
        mask &= df["Response"] == 1
    elif response_filter == "Not Accepted":
        mask &= df["Response"] == 0
    return df.loc[mask].copy()


def count_active_filters(
    bundle: ModelBundle,
    *,
    age_range: tuple[int, int],
    income_range: tuple[float, float],
    spending_range: tuple[float, float],
    segments: list[str],
    response_filter: str,
    educations: list[str],
    marital_values: list[str],
    marital_col: str,
) -> int:
    """Count how many filter controls differ from their default full-dataset range."""
    df = bundle.df
    active = 0
    if age_range != (int(df["Age"].min()), int(df["Age"].max())):
        active += 1
    if income_range != (int(np.floor(df["Income"].min())), int(np.ceil(df["Income"].max()))):
        active += 1
    if spending_range != (int(df["Total_Spending"].min()), int(df["Total_Spending"].max())):
        active += 1
    if len(segments) < len(bundle.segment_order):
        active += 1
    if response_filter != "All":
        active += 1
    if len(educations) < df["Education"].nunique():
        active += 1
    if len(marital_values) < df[marital_col].nunique():
        active += 1
    return active


def build_notifications(bundle: ModelBundle, view: pd.DataFrame) -> list[dict[str, str]]:
    """Compute real, data-driven notifications for the top header bell menu."""
    alerts: list[dict[str, str]] = []
    total_all = len(bundle.df)
    if len(view) < total_all:
        alerts.append(
            {
                "title": "Filtered View Active",
                "detail": f"Showing {len(view):,} of {total_all:,} customers ({len(view)/total_all:.1%}).",
                "tone": "blue",
            }
        )
    if not view.empty:
        resp_by_seg = view.groupby("Segment")["Response"].mean()
        top_seg = resp_by_seg.idxmax()
        alerts.append(
            {
                "title": "Top Campaign Responder",
                "detail": f"{top_seg} leads at {resp_by_seg.max():.1%} response rate.",
                "tone": "green",
            }
        )
        complaints = int(view["Complain"].sum())
        if complaints > 0:
            alerts.append(
                {
                    "title": "Customer Complaints Logged",
                    "detail": f"{complaints:,} customer(s) in the current view reported a complaint.",
                    "tone": "orange",
                }
            )
        spend_by_seg = view.groupby("Segment")["Total_Spending"].sum()
        alerts.append(
            {
                "title": "Highest Revenue Segment",
                "detail": f"{spend_by_seg.idxmax()} accounts for ${spend_by_seg.max():,.0f} total spend.",
                "tone": "purple",
            }
        )
    if bundle.raw_df is not None:
        raw_nulls = int(bundle.raw_df.isnull().sum().sum())
        if raw_nulls > 0:
            alerts.append(
                {
                    "title": "Raw Data Imputation Note",
                    "detail": f"{raw_nulls} missing value(s) detected in raw CSV; processed data is complete.",
                    "tone": "cyan",
                }
            )
    return alerts


def predict_customer(bundle: ModelBundle, row: dict) -> tuple[int, np.ndarray, pd.DataFrame]:
    """Run the existing scaler -> PCA -> KNN pipeline for a single customer input."""
    new_df = pd.get_dummies(pd.DataFrame([row]), columns=CAT_COLS, dtype=float)
    aligned = new_df.reindex(columns=bundle.feature_columns, fill_value=0)
    point = bundle.pca.transform(bundle.scaler.transform(aligned))
    proba = bundle.knn.predict_proba(point)[0]
    pred_cluster = int(bundle.knn.classes_[int(np.argmax(proba))])
    match_df = pd.DataFrame(
        {
            "Segment": [bundle.names[int(c)] for c in bundle.knn.classes_],
            "Cluster": [int(c) for c in bundle.knn.classes_],
            "Share": proba,
        }
    ).sort_values("Share", ascending=True)
    return pred_cluster, point[0], match_df


def build_schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize column types, nulls, uniqueness, and sample values."""
    rows = []
    n = len(df)
    for col in df.columns:
        s = df[col]
        nulls = int(s.isna().sum())
        sample_vals = s.dropna().head(1).tolist()
        sample_str = str(sample_vals[0]) if sample_vals else "—"
        if len(sample_str) > 28:
            sample_str = sample_str[:25] + "..."
        rows.append(
            {
                "Column": col,
                "Data Type": str(s.dtype),
                "Non-Null": n - nulls,
                "Missing": nulls,
                "Missing %": round((nulls / n) * 100, 2) if n else 0.0,
                "Unique Values": int(s.nunique(dropna=True)),
                "Sample Value": sample_str,
            }
        )
    return pd.DataFrame(rows)


def get_channel_averages(view: pd.DataFrame) -> pd.DataFrame:
    """Return average purchases across available purchase channels."""
    overall = (
        view[list(CHANNELS.keys())]
        .mean()
        .rename(index=CHANNELS)
        .reset_index()
    )
    overall.columns = ["Channel", "Avg Purchases"]
    return overall
