"""Segments page: cluster distribution, profile comparison, averages, and PCA visualization."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import (
    build_cluster_distribution,
    build_feature_boxplot,
    build_pca_scatter_2d,
    build_pca_scatter_3d,
    build_profile_heatmap,
    build_profile_radar,
    build_segment_metric_bar,
    render_chart,
)
from src.components import render_page_heading, render_segment_cards
from src.config import FEATURE_LABELS, PROFILE_FEATURES
from src.data import ModelBundle


def render_segments(
    bundle: ModelBundle,
    base_df: pd.DataFrame,
    *,
    theme_mode: str,
    mobile: bool,
) -> pd.DataFrame:
    """Render Segment Profiles page with consistent SaaS styling."""
    active_df = base_df if not base_df.empty else bundle.df
    render_page_heading(
        "Segment Profiles",
        "Compare cluster sizes, spending habits, demographics, and feature profiles side by side.",
        badge_text=f"{active_df['Cluster'].nunique()} segments · {len(active_df):,} customers",
    )

    if base_df.empty:
        st.warning("Search/period filter returned 0 customers. Showing full dataset profiles instead.")

    render_segment_cards(active_df, bundle, theme_mode=theme_mode)

    # Cluster distribution (full width for crisp labels)
    render_chart(
        build_cluster_distribution(active_df, bundle, theme_mode=theme_mode),
        "Cluster Distribution",
        "Customer count and share across the five segments",
        theme_mode=theme_mode,
        height=310,
        mobile=mobile,
        show_legend=False,
        key="seg_dist",
    )

    # Avg Income + Avg Spending side-by-side (generous width for long segment names)
    c1, c2 = st.columns(2, gap="medium")
    render_chart(
        build_segment_metric_bar(
            active_df, "Income", bundle, prefix="$", theme_mode=theme_mode
        ),
        "Average Income per Segment",
        "Mean annual household income",
        theme_mode=theme_mode,
        height=330,
        where=c1,
        mobile=mobile,
        show_legend=False,
        key="seg_avg_inc",
    )
    render_chart(
        build_segment_metric_bar(
            active_df, "Total_Spending", bundle, prefix="$", theme_mode=theme_mode
        ),
        "Average Spending per Segment",
        "Mean total customer spend",
        theme_mode=theme_mode,
        height=330,
        where=c2,
        mobile=mobile,
        show_legend=False,
        key="seg_avg_spend",
    )

    # Radar + Standardized Heatmap
    means = active_df.groupby("Segment")[PROFILE_FEATURES].mean()
    means = means.reindex([s for s in bundle.segment_order if s in means.index])

    left, right = st.columns([2, 3], gap="medium")
    render_chart(
        build_profile_radar(means, bundle, theme_mode=theme_mode),
        "Customer Profile Comparison",
        "Normalized relative score across key traits (1.0 = highest segment)",
        theme_mode=theme_mode,
        height=490,
        where=left,
        mobile=mobile,
        show_legend=True,
        key="seg_radar",
    )
    render_chart(
        build_profile_heatmap(means, theme_mode=theme_mode, mobile=mobile),
        "Segment Characteristics Heatmap",
        "Actual mean values annotated; color reflects row-wise Z-score",
        theme_mode=theme_mode,
        height=490,
        where=right,
        mobile=mobile,
        show_legend=False,
        key="seg_heatmap",
    )

    # Feature Distribution Box Plot + PCA Cluster Visualization
    b_left, b_right = st.columns([1.05, 1], gap="medium")
    with b_left:
        feat = st.selectbox(
            "Compare distribution of",
            options=PROFILE_FEATURES,
            format_func=lambda f: FEATURE_LABELS.get(f, f),
            key="seg_box_feat",
        )
        render_chart(
            build_feature_boxplot(active_df, feat, bundle),
            f"Distribution: {FEATURE_LABELS.get(feat, feat)}",
            "Median, quartiles, and spread across segments",
            theme_mode=theme_mode,
            height=410,
            where=b_left,
            mobile=mobile,
            show_legend=False,
            key="seg_boxplot",
        )
    with b_right:
        pca_dim = st.radio(
            "PCA projection",
            options=["2D PCA", "3D PCA"],
            horizontal=True,
            label_visibility="collapsed",
            key="seg_pca_dim",
        )
        pca_fig = (
            build_pca_scatter_2d(active_df, bundle, theme_mode=theme_mode)
            if pca_dim == "2D PCA"
            else build_pca_scatter_3d(active_df, bundle, theme_mode=theme_mode)
        )
        render_chart(
            pca_fig,
            f"Cluster Visualization ({pca_dim})",
            "PCA projection of standardized customer features",
            theme_mode=theme_mode,
            height=410,
            where=b_right,
            mobile=mobile,
            show_legend=True,
            key="seg_pca",
        )

    return active_df
