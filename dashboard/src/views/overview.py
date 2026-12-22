"""Overview page: KPIs, expandable filters, 2x2 core analytics charts, and PCA explorer."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import (
    build_channel_bar,
    build_income_spend_scatter,
    build_pca_scatter_3d,
    build_response_bar,
    build_segment_donut,
    build_spending_bar,
    render_chart,
)
from src.components import (
    render_filter_panel,
    render_kpi_cards,
    render_page_heading,
)
from src.config import KPI_ACCENTS
from src.data import ModelBundle


def _delta_badge(view_mean: float, all_mean: float, filtered: bool, fallback: str) -> tuple[str, str]:
    """Return formatted badge text and tone comparing filtered mean to full dataset."""
    if not filtered or all_mean == 0:
        return fallback, "neu"
    pct = (view_mean / all_mean) - 1.0
    if abs(pct) < 0.001:
        return "0.0% vs all", "neu"
    return f"{pct:+.1%} vs all", "pos" if pct > 0 else "neg"


def render_overview(
    bundle: ModelBundle,
    base_df: pd.DataFrame,
    *,
    theme_mode: str,
    mobile: bool,
) -> pd.DataFrame:
    """Render the main Customer Overview dashboard."""
    view = render_filter_panel(bundle, base_df, prefix="overview")

    total_all = len(bundle.df)
    is_filtered = len(view) != total_all
    badge_text = (
        f"{len(view):,} of {total_all:,} customers"
        if is_filtered
        else f"{total_all:,} active customers"
    )
    render_page_heading(
        "Customer Overview",
        "Who your customers are, what they spend, and how they respond.",
        badge_text=badge_text,
    )

    if view.empty:
        st.info("No customers match your current filters or search. Adjust Filters or click Reset Filters.")
        return view

    avg_inc = float(view["Income"].mean())
    all_inc = float(bundle.df["Income"].mean())
    med_inc = float(view["Income"].median())

    avg_spend = float(view["Total_Spending"].mean())
    all_spend = float(bundle.df["Total_Spending"].mean())
    spend_ratio = (avg_spend / avg_inc) if avg_inc > 0 else 0.0

    resp_rate = float(view["Response"].mean())
    all_resp = float(bundle.df["Response"].mean())
    accepted_count = int(view["Response"].sum())

    inc_badge, inc_tone = _delta_badge(avg_inc, all_inc, is_filtered, f"Med ${med_inc:,.0f}")
    sp_badge, sp_tone = _delta_badge(avg_spend, all_spend, is_filtered, f"{spend_ratio:.1%} of income")
    resp_badge, resp_tone = _delta_badge(resp_rate, all_resp, is_filtered, f"{accepted_count:,} accepted")

    render_kpi_cards(
        [
            {
                "label": "Total Customers",
                "value": f"{len(view):,}",
                "sub": f"{len(view)/total_all:.1%} of dataset",
                "badge": f"{view['Cluster'].nunique()} segments",
                "badge_tone": "neu",
                "accent": KPI_ACCENTS["customers"],
                "icon": "users",
            },
            {
                "label": "Average Income",
                "value": f"${avg_inc:,.0f}",
                "sub": "Annual household mean",
                "badge": inc_badge,
                "badge_tone": inc_tone,
                "accent": KPI_ACCENTS["income"],
                "icon": "dollar",
            },
            {
                "label": "Average Spending",
                "value": f"${avg_spend:,.0f}",
                "sub": f"Total ${view['Total_Spending'].sum()/1_000_000:.2f}M",
                "badge": sp_badge,
                "badge_tone": sp_tone,
                "accent": KPI_ACCENTS["spending"],
                "icon": "bag",
            },
            {
                "label": "Campaign Response Rate",
                "value": f"{resp_rate:.1%}",
                "sub": f"{accepted_count:,} of {len(view):,} accepted",
                "badge": resp_badge,
                "badge_tone": resp_tone,
                "accent": KPI_ACCENTS["response"],
                "icon": "trending",
            },
        ],
        theme_mode=theme_mode,
    )

    # Row 1: Segment Share (Donut) + Total Spending by Segment (Horizontal Bar)
    col1, col2 = st.columns([1, 1.15], gap="medium")
    render_chart(
        build_segment_donut(view, bundle, theme_mode=theme_mode),
        "Segment Share",
        "Customer distribution across the five clusters",
        theme_mode=theme_mode,
        height=370,
        where=col1,
        mobile=mobile,
        show_legend=True,
        key="ov_donut",
    )
    render_chart(
        build_spending_bar(view, bundle, theme_mode=theme_mode),
        "Total Spending by Segment",
        "Cumulative spending contributed by each customer group",
        theme_mode=theme_mode,
        height=370,
        where=col2,
        mobile=mobile,
        show_legend=False,
        key="ov_spend",
    )

    # Row 2: Average Purchases by Channel + Campaign Response Rate
    col3, col4 = st.columns([1.15, 1], gap="medium")
    with col3:
        channel_mode = st.radio(
            "Channel view",
            options=["By Segment", "Overall Average"],
            horizontal=True,
            label_visibility="collapsed",
            key="ov_channel_mode",
        )
        by_seg = channel_mode == "By Segment"
        render_chart(
            build_channel_bar(view, bundle, by_segment=by_seg, theme_mode=theme_mode),
            "Average Purchases by Channel",
            "Compare mean purchases across Web, Catalog, Store, and Deals",
            theme_mode=theme_mode,
            height=360,
            where=col3,
            mobile=mobile,
            show_legend=by_seg,
            key="ov_channel",
        )
    with col4:
        # Align top spacing with radio control in left column
        st.markdown('<div style="height: 2.35rem;"></div>', unsafe_allow_html=True)
        render_chart(
            build_response_bar(view, bundle, theme_mode=theme_mode),
            "Campaign Response Rate",
            "Share of customers who accepted the latest campaign",
            theme_mode=theme_mode,
            height=360,
            where=col4,
            mobile=mobile,
            show_legend=False,
            key="ov_response",
        )

    # Row 3: Preserved deep-dive charts (Income vs Spending + 3D PCA Clusters)
    st.markdown('<div class="ciq-section-label">Deep-Dive Cluster Explorer</div>', unsafe_allow_html=True)
    col5, col6 = st.columns([1.08, 1], gap="medium")
    render_chart(
        build_income_spend_scatter(view, bundle, theme_mode=theme_mode),
        "Income vs Spending",
        "Relationship between household income and total spending",
        theme_mode=theme_mode,
        height=440,
        where=col5,
        mobile=mobile,
        show_legend=True,
        key="ov_scatter",
    )
    render_chart(
        build_pca_scatter_3d(view, bundle, theme_mode=theme_mode),
        "Clusters in 3D (PCA)",
        "Three-component projection of standardized customer features",
        theme_mode=theme_mode,
        height=440,
        where=col6,
        mobile=mobile,
        show_legend=True,
        key="ov_pca3d",
    )

    return view
