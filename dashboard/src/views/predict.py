"""Predict page: customer feature input form and predicted segment insights."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import (
    build_neighbor_bar,
    build_prediction_position_scatter,
    render_chart,
)
from src.components import ICONS, _render_html, render_page_heading
from src.config import SEGMENT_ACTIONS, SEGMENT_COLORS, hex_to_rgba
from src.data import ModelBundle, predict_customer


def render_predict(
    bundle: ModelBundle,
    *,
    theme_mode: str,
    mobile: bool,
) -> pd.DataFrame:
    """Render Predict Customer Segment page using the existing ML pipeline."""
    render_page_heading(
        "Predict Customer Segment",
        "Enter a customer's profile and buying behavior to identify their closest segment.",
        badge_text="KNN (k=15) on PCA + Ward clusters",
    )

    df = bundle.df
    edu_opts = sorted(df["Education"].unique().tolist())
    live_opts = sorted(df["Living_With"].unique().tolist())

    left, right = st.columns([1.28, 1], gap="large")
    with left, st.form("ciq_predict_form"):
        _render_html('<div class="ciq-section-label" style="margin-top:0;">About the Customer</div>')
        a, b = st.columns(2, gap="medium")
        row = {
            "Education": a.selectbox("Education", edu_opts),
            "Living_With": b.selectbox("Living With", live_opts),
            "Age": a.slider("Age", 18, 89, 45),
            "Total_Children": b.slider("Children at Home", 0, 3, 1),
            "Income": a.number_input("Annual Income ($)", 0, 599999, 50000, step=1000),
            "Customer_Tenure_Days": b.slider("Days as Customer", 0, 700, 350),
        }

        _render_html('<div class="ciq-section-label">Buying Behavior</div>')
        c, d = st.columns(2, gap="medium")
        row.update(
            {
                "Total_Spending": c.number_input("Total Spending ($)", 0, 3000, 500, step=50),
                "Recency": d.slider("Days Since Last Purchase", 0, 99, 30),
                "NumWebPurchases": c.slider("Web Purchases", 0, 30, 4),
                "NumCatalogPurchases": d.slider("Catalog Purchases", 0, 30, 2),
                "NumStorePurchases": c.slider("Store Purchases", 0, 15, 5),
                "NumDealsPurchases": d.slider("Deal Purchases", 0, 15, 2),
                "NumWebVisitsMonth": c.slider("Web Visits per Month", 0, 20, 5),
                "Response": int(c.toggle("Accepted Last Campaign")),
                "Complain": int(d.toggle("Has Complained")),
            }
        )
        submitted = st.form_submit_button(
            "Predict Segment",
            icon=":material/auto_awesome:",
            type="primary",
            width="stretch",
        )

    with right:
        if not submitted:
            legend_rows = "".join(
                f'<div class="ciq-legend-row">'
                f'<span class="ciq-legend-dot" style="background:{SEGMENT_COLORS[i]};"></span>'
                f'<span><strong>C{i}:</strong> {bundle.names[i]}</span></div>'
                for i in sorted(bundle.names)
            )
            _render_html(
                f"""
                <div class="ciq-empty-state">
                    <div>{ICONS['sparkle']}</div>
                    <div class="ciq-empty-title">Ready to classify a customer</div>
                    <div class="ciq-empty-sub">
                        Fill out the customer details on the left and click
                        <strong>Predict Segment</strong> to see the matched cluster,
                        confidence breakdown, and recommended action.
                    </div>
                    <div class="ciq-legend-list">{legend_rows}</div>
                </div>
                """
            )
            return df

        try:
            pred, _point, match_df = predict_customer(bundle, row)
        except Exception as exc:
            st.error(f"Could not generate prediction: {exc}")
            return df

        pred_color = SEGMENT_COLORS[pred]
        chip_bg = hex_to_rgba(pred_color, 0.16 if theme_mode == "dark" else 0.12)
        confidence = float(match_df["Share"].max())
        seg_df = df[df["Cluster"] == pred]

        _render_html(
            f"""
            <div class="ciq-result-card" style="--card-accent:{pred_color};">
                <div class="ciq-result-kicker">Predicted Cluster {pred}</div>
                <div class="ciq-result-title">{bundle.names[pred]}</div>
                <span class="ciq-result-chip" style="background:{chip_bg};color:{pred_color};">
                    {confidence:.0%} match among 15 nearest customers
                </span>
                <div class="ciq-result-action">
                    <strong>Recommended Marketing Action</strong>
                    {SEGMENT_ACTIONS[pred]}
                </div>
            </div>
            """
        )

        # Segment insights comparison card
        inc_diff = ((row["Income"] / seg_df["Income"].mean()) - 1) * 100 if seg_df["Income"].mean() else 0
        sp_diff = (
            ((row["Total_Spending"] / seg_df["Total_Spending"].mean()) - 1) * 100
            if seg_df["Total_Spending"].mean()
            else 0
        )
        with st.container(border=True):
            _render_html('<div class="ciq-chart-title">Segment Characteristics &amp; Insights</div>')
            _render_html(
                f"""
                <div class="ciq-insight-list">
                    <div class="ciq-insight-item">
                        <span>Cluster Size</span>
                        <span>{len(seg_df):,} customers ({len(seg_df)/len(df):.1%})</span>
                    </div>
                    <div class="ciq-insight-item">
                        <span>Cluster Avg Income</span>
                        <span>${seg_df['Income'].mean():,.0f} ({inc_diff:+.0f}% input)</span>
                    </div>
                    <div class="ciq-insight-item">
                        <span>Cluster Avg Spending</span>
                        <span>${seg_df['Total_Spending'].mean():,.0f} ({sp_diff:+.0f}% input)</span>
                    </div>
                    <div class="ciq-insight-item">
                        <span>Cluster Response Rate</span>
                        <span>{seg_df['Response'].mean():.1%}</span>
                    </div>
                    <div class="ciq-insight-item">
                        <span>Avg Web / Store Purchases</span>
                        <span>{seg_df['NumWebPurchases'].mean():.1f} web &middot; {seg_df['NumStorePurchases'].mean():.1f} store</span>
                    </div>
                </div>
                """
            )

        render_chart(
            build_neighbor_bar(match_df, bundle, theme_mode=theme_mode),
            "Similar Customers by Segment",
            "Neighbor voting distribution (k=15)",
            theme_mode=theme_mode,
            height=265,
            mobile=mobile,
            show_legend=False,
            key="pred_neighbors",
        )
        render_chart(
            build_prediction_position_scatter(df, row, bundle, theme_mode=theme_mode),
            "Where This Customer Sits",
            "Red star marks the entered customer vs existing segments",
            theme_mode=theme_mode,
            height=315,
            mobile=mobile,
            show_legend=False,
            key="pred_pos",
        )

    return df
