"""Data page: filtered preview, schema & missing values, descriptive stats, and CSV export."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.components import render_filter_panel, render_kpi_cards, render_page_heading
from src.config import KPI_ACCENTS
from src.data import ModelBundle, build_schema_summary


def render_data_view(
    bundle: ModelBundle,
    base_df: pd.DataFrame,
    *,
    theme_mode: str,
) -> pd.DataFrame:
    """Render Customer Data explorer with schema, missing summary, stats, and CSV download."""
    view = render_filter_panel(bundle, base_df, prefix="data")
    drop_pca = [c for c in ["PC1", "PC2", "PC3"] if c in view.columns]
    export_df = view.drop(columns=drop_pca)

    render_page_heading(
        "Customer Data",
        "Inspect the processed dataset, audit column quality, review summary statistics, and export CSV.",
        badge_text=f"{len(export_df):,} rows · {export_df.shape[1]} columns",
    )

    if view.empty:
        st.info("No customers match your current filters or search. Adjust Filters or click Reset Filters.")
        return view

    proc_missing = int(export_df.isna().sum().sum())
    raw_missing = int(bundle.raw_df.isna().sum().sum()) if bundle.raw_df is not None else 0
    num_cols = export_df.select_dtypes(include="number").shape[1]

    render_kpi_cards(
        [
            {
                "label": "Rows (Filtered)",
                "value": f"{len(export_df):,}",
                "sub": f"of {len(bundle.df):,} total records",
                "badge": f"{len(export_df)/len(bundle.df):.1%}",
                "badge_tone": "neu",
                "accent": KPI_ACCENTS["customers"],
                "icon": "database",
            },
            {
                "label": "Columns",
                "value": f"{export_df.shape[1]}",
                "sub": f"{num_cols} numeric features",
                "badge": f"{export_df.shape[1] - num_cols} categorical/other",
                "badge_tone": "neu",
                "accent": KPI_ACCENTS["income"],
                "icon": "columns",
            },
            {
                "label": "Missing Values",
                "value": f"{proc_missing:,}",
                "sub": "In current processed view",
                "badge": f"{raw_missing} in raw CSV" if bundle.raw_df is not None else "Complete",
                "badge_tone": "pos" if proc_missing == 0 else "neg",
                "accent": KPI_ACCENTS["spending"],
                "icon": "alert",
            },
            {
                "label": "Unique Segments",
                "value": f"{export_df['Cluster'].nunique()}",
                "sub": "Active clusters represented",
                "badge": "Ward k=5",
                "badge_tone": "neu",
                "accent": KPI_ACCENTS["cyan"],
                "icon": "hash",
            },
        ],
        theme_mode=theme_mode,
    )

    tab_preview, tab_schema, tab_stats = st.tabs(
        ["Dataset Preview", "Data Types & Missing", "Descriptive Statistics"]
    )

    with tab_preview:
        top_l, top_r = st.columns([3.5, 1.2])
        with top_l:
            show_pca = st.toggle(
                "Include PCA coordinates (PC1, PC2, PC3)",
                value=False,
                key="data_show_pca",
            )
        display_df = (view if show_pca else export_df).copy()
        if "Dt_Customer" in display_df.columns:
            display_df["Dt_Customer"] = display_df["Dt_Customer"].dt.strftime("%Y-%m-%d")
        with top_r:
            st.download_button(
                "Download CSV",
                data=display_df.to_csv(index=False).encode("utf-8"),
                file_name="customeriq_filtered_segments.csv",
                mime="text/csv",
                type="primary",
                icon=":material/download:",
                width="stretch",
            )
        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch",
            height=500,
        )

    with tab_schema:
        st.markdown('<div class="ciq-section-label">Active Dataset Schema &amp; Missing Summary</div>', unsafe_allow_html=True)
        schema_df = build_schema_summary(export_df)
        st.dataframe(schema_df, hide_index=True, width="stretch", height=420)

        if bundle.raw_df is not None:
            raw_nulls = bundle.raw_df.isna().sum()
            raw_nulls = raw_nulls[raw_nulls > 0]
            if not raw_nulls.empty:
                st.markdown(
                    '<div class="ciq-section-label">Raw Source CSV Missing Values (Pre-Cleaning)</div>',
                    unsafe_allow_html=True,
                )
                raw_summary = pd.DataFrame(
                    {
                        "Column": raw_nulls.index,
                        "Raw Missing Count": raw_nulls.values,
                        "Raw Missing %": (raw_nulls.values / len(bundle.raw_df) * 100).round(2),
                        "Handling": "Median imputed during preprocessing",
                    }
                )
                st.dataframe(raw_summary, hide_index=True, width="stretch")
            else:
                st.success("Raw source dataset has zero missing values.")

    with tab_stats:
        st.markdown('<div class="ciq-section-label">Descriptive Statistics (Numeric Columns)</div>', unsafe_allow_html=True)
        stats = export_df.select_dtypes(include="number").describe().T.round(2)
        stats.index.name = "Feature"
        st.dataframe(stats.reset_index(), hide_index=True, width="stretch", height=480)

    return view
