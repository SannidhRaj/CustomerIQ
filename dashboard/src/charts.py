"""Theme-aware interactive Plotly chart builders for CustomerIQ."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.config import (
    CHANNELS,
    FEATURE_LABELS,
    RADAR_AXES,
    SEGMENT_COLORS,
    get_theme,
    hex_to_rgba,
)
from src.data import ModelBundle


def render_chart(
    fig: go.Figure,
    title: str,
    subtitle: str = "",
    *,
    theme_mode: str = "light",
    height: int = 360,
    where=st,
    mobile: bool = False,
    show_legend: bool = True,
    legend_bottom: bool = True,
    key: str | None = None,
) -> None:
    """Render a Plotly figure inside a polished SaaS rounded card container."""
    t = get_theme(theme_mode)

    legend_cfg = (
        dict(
            orientation="h",
            y=-0.22 if mobile else -0.20,
            x=0.5,
            xanchor="center",
            title_text="",
            font=dict(size=11, color=t["text_secondary"], family="Inter, sans-serif"),
            bgcolor="rgba(0,0,0,0)",
        )
        if (show_legend and legend_bottom)
        else dict(
            title_text="",
            font=dict(size=11, color=t["text_secondary"], family="Inter, sans-serif"),
            bgcolor="rgba(0,0,0,0)",
        )
    )

    fig.update_layout(
        height=min(height, 390) if mobile else height,
        font=dict(family="Inter, sans-serif", size=12, color=t["text_secondary"]),
        paper_bgcolor=t["chart_paper"],
        plot_bgcolor=t["chart_plot"],
        margin=dict(l=12, r=18, t=18, b=48 if (show_legend and legend_bottom) else 28),
        hoverlabel=dict(
            bgcolor=t["hover_bg"],
            bordercolor=t["border"],
            font_color=t["hover_text"],
            font_family="Inter, sans-serif",
            font_size=12,
        ),
        showlegend=show_legend,
        legend=legend_cfg,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        automargin=True,
        tickfont=dict(color=t["text_muted"], size=11),
        title_font=dict(color=t["text_secondary"], size=12),
    )
    fig.update_yaxes(
        gridcolor=t["grid"],
        zeroline=False,
        automargin=True,
        tickfont=dict(color=t["text_muted"], size=11),
        title_font=dict(color=t["text_secondary"], size=12),
    )

    if mobile:
        fig.update_layout(dragmode=False, font_size=10.5)
        fig.update_xaxes(fixedrange=True)
        fig.update_yaxes(fixedrange=True)
        config = {"displayModeBar": False, "scrollZoom": False, "responsive": True}
    else:
        config = {
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": False,
            "responsive": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
        }

    with where.container(border=True):
        sub_html = f'<div class="ciq-chart-sub">{subtitle}</div>' if subtitle else ""
        st.markdown(
            f'<div class="ciq-chart-title">{title}</div>{sub_html}',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            fig,
            theme=None,
            width="stretch",
            config=config,
            key=key,
        )


def build_segment_donut(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Donut chart showing customer share across segments with center total."""
    t = get_theme(theme_mode)
    counts = (
        view["Segment"]
        .value_counts()
        .reindex(bundle.segment_order, fill_value=0)
        .reset_index()
    )
    counts.columns = ["Segment", "Customers"]
    counts = counts[counts["Customers"] > 0]

    fig = px.pie(
        counts,
        names="Segment",
        values="Customers",
        hole=0.66,
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=12, color="#FFFFFF", family="Inter, sans-serif"),
        marker=dict(line=dict(color=t["surface"], width=2.5)),
        hovertemplate="<b>%{label}</b><br>Customers: %{value:,}<br>Share: %{percent}<extra></extra>",
        sort=False,
    )
    fig.add_annotation(
        text=(
            f"<b style='font-size:26px;color:{t['text']}'>{len(view):,}</b>"
            f"<br><span style='font-size:11px;color:{t['text_muted']}'>Customers</span>"
        ),
        showarrow=False,
        align="center",
    )
    return fig


def build_spending_bar(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Horizontal bar chart of total spending by segment with value labels."""
    t = get_theme(theme_mode)
    total = (
        view.groupby("Segment", as_index=False)["Total_Spending"]
        .sum()
        .sort_values("Total_Spending", ascending=True)
    )
    total["Label"] = total["Total_Spending"].apply(
        lambda v: f"${v/1_000_000:.2f}M" if v >= 1_000_000 else f"${v/1_000:,.1f}K"
    )

    fig = px.bar(
        total,
        x="Total_Spending",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=bundle.color_map,
        text="Label",
    )
    fig.update_traces(
        marker_cornerradius=8,
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=11.5, color=t["text_secondary"]),
        hovertemplate="<b>%{y}</b><br>Total Spending: $%{x:,.0f}<extra></extra>",
    )
    max_val = float(total["Total_Spending"].max()) if len(total) else 1.0
    fig.update_layout(xaxis_title="", yaxis_title="", bargap=0.34)
    fig.update_xaxes(
        showgrid=True,
        gridcolor=t["grid"],
        tickprefix="$",
        range=[0, max_val * 1.24],
    )
    fig.update_yaxes(showgrid=False)
    return fig


def build_channel_bar(
    view: pd.DataFrame,
    bundle: ModelBundle,
    *,
    by_segment: bool = True,
    theme_mode: str = "light",
) -> go.Figure:
    """Vertical bar chart comparing average purchases across available channels."""
    t = get_theme(theme_mode)
    if by_segment:
        ch = (
            view.groupby("Segment")[list(CHANNELS.keys())]
            .mean()
            .rename(columns=CHANNELS)
            .reset_index()
        )
        melted = ch.melt("Segment", var_name="Channel", value_name="Avg_Purchases")
        fig = px.bar(
            melted,
            x="Channel",
            y="Avg_Purchases",
            color="Segment",
            barmode="group",
            color_discrete_map=bundle.color_map,
            category_orders={
                "Segment": bundle.segment_order,
                "Channel": list(CHANNELS.values()),
            },
        )
        fig.update_traces(
            marker_cornerradius=6,
            hovertemplate="<b>%{fullData.name}</b><br>%{x}: %{y:.2f} avg purchases<extra></extra>",
        )
        fig.update_layout(xaxis_title="", yaxis_title="Avg Purchases", bargap=0.22, bargroupgap=0.08)
    else:
        overall = (
            view[list(CHANNELS.keys())]
            .mean()
            .rename(index=CHANNELS)
            .reset_index()
        )
        overall.columns = ["Channel", "Avg_Purchases"]
        fig = px.bar(
            overall,
            x="Channel",
            y="Avg_Purchases",
            color="Channel",
            color_discrete_sequence=SEGMENT_COLORS[:4],
            text=overall["Avg_Purchases"].map(lambda v: f"{v:.2f}"),
        )
        fig.update_traces(
            marker_cornerradius=9,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=12, color=t["text_secondary"]),
            hovertemplate="<b>%{x}</b><br>Average Purchases: %{y:.2f}<extra></extra>",
        )
        max_val = float(overall["Avg_Purchases"].max()) if len(overall) else 1.0
        fig.update_layout(xaxis_title="", yaxis_title="Avg Purchases", bargap=0.42)
        fig.update_yaxes(range=[0, max_val * 1.24])
    return fig


def build_response_bar(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Horizontal bar chart comparing campaign response rate across segments."""
    t = get_theme(theme_mode)
    resp = (
        view.groupby("Segment", as_index=False)["Response"]
        .mean()
        .sort_values("Response", ascending=True)
    )
    resp["Label"] = resp["Response"].map(lambda v: f"{v:.1%}")

    fig = px.bar(
        resp,
        x="Response",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=bundle.color_map,
        text="Label",
    )
    fig.update_traces(
        marker_cornerradius=8,
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=11.5, color=t["text_secondary"]),
        hovertemplate="<b>%{y}</b><br>Response Rate: %{x:.1%}<extra></extra>",
    )
    max_val = max(float(resp["Response"].max()), 0.05) if len(resp) else 0.1
    fig.update_layout(xaxis_title="", yaxis_title="", xaxis_tickformat=".0%", bargap=0.34)
    fig.update_xaxes(showgrid=True, gridcolor=t["grid"], range=[0, max_val * 1.26])
    fig.update_yaxes(showgrid=False)
    return fig


def build_income_spend_scatter(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Scatter plot of Total Spending vs Income colored by segment."""
    t = get_theme(theme_mode)
    fig = px.scatter(
        view,
        x="Total_Spending",
        y="Income",
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
        opacity=0.72,
        custom_data=["Age", "Education", "Response"],
    )
    fig.update_traces(
        marker=dict(size=6.5, line=dict(width=0.6, color=t["marker_outline"])),
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"
            "Spending: $%{x:,.0f}<br>"
            "Income: $%{y:,.0f}<br>"
            "Age: %{customdata[0]} · %{customdata[1]}<extra></extra>"
        ),
    )
    fig.update_layout(xaxis_title="Total Spending ($)", yaxis_title="Annual Income ($)")
    fig.update_xaxes(showgrid=True, gridcolor=t["grid"], tickprefix="$")
    fig.update_yaxes(tickprefix="$")
    return fig


def build_pca_scatter_3d(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """3D PCA cluster visualization preserving the existing model view."""
    t = get_theme(theme_mode)
    fig = px.scatter_3d(
        view,
        x="PC1",
        y="PC2",
        z="PC3",
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
        opacity=0.78,
    )
    fig.update_traces(
        marker=dict(size=3.2, line=dict(width=0)),
        hovertemplate="<b>%{fullData.name}</b><br>PC1: %{x:.2f}<br>PC2: %{y:.2f}<br>PC3: %{z:.2f}<extra></extra>",
    )
    axis_style = dict(
        gridcolor=t["grid"],
        showbackground=False,
        color=t["text_muted"],
        zerolinecolor=t["border_strong"],
    )
    fig.update_layout(
        scene=dict(
            xaxis=axis_style,
            yaxis=axis_style,
            zaxis=axis_style,
            bgcolor="rgba(0,0,0,0)",
        ),
        scene_camera=dict(eye=dict(x=1.55, y=1.55, z=1.15)),
        margin=dict(l=0, r=0, t=8, b=40),
    )
    return fig


def build_pca_scatter_2d(
    view: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """2D PCA cluster visualization for quick segment separation inspection."""
    t = get_theme(theme_mode)
    var = bundle.pca.explained_variance_ratio_ * 100
    fig = px.scatter(
        view,
        x="PC1",
        y="PC2",
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
        opacity=0.72,
    )
    fig.update_traces(
        marker=dict(size=6.5, line=dict(width=0.5, color=t["marker_outline"])),
        hovertemplate="<b>%{fullData.name}</b><br>PC1: %{x:.2f}<br>PC2: %{y:.2f}<extra></extra>",
    )
    fig.update_layout(
        xaxis_title=f"PC1 ({var[0]:.1f}% variance)",
        yaxis_title=f"PC2 ({var[1]:.1f}% variance)",
    )
    fig.update_xaxes(showgrid=True, gridcolor=t["grid"])
    return fig


def build_segment_metric_bar(
    df: pd.DataFrame,
    metric: str,
    bundle: ModelBundle,
    *,
    prefix: str = "$",
    theme_mode: str = "light",
) -> go.Figure:
    """Horizontal bar comparing average Income or Total_Spending across segments."""
    t = get_theme(theme_mode)
    agg = (
        df.groupby("Segment", as_index=False)[metric]
        .mean()
        .sort_values(metric, ascending=True)
    )
    agg["Label"] = agg[metric].map(lambda v: f"{prefix}{v:,.0f}")
    fig = px.bar(
        agg,
        x=metric,
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=bundle.color_map,
        text="Label",
    )
    fig.update_traces(
        marker_cornerradius=8,
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=11.5, color=t["text_secondary"]),
        hovertemplate=f"<b>%{{y}}</b><br>Average: {prefix}%{{x:,.0f}}<extra></extra>",
    )
    max_val = float(agg[metric].max()) if len(agg) else 1.0
    fig.update_layout(xaxis_title="", yaxis_title="", bargap=0.35, margin=dict(l=12, r=36, t=18, b=28))
    fig.update_xaxes(
        showgrid=True,
        gridcolor=t["grid"],
        tickprefix=prefix,
        range=[0, max_val * 1.30],
    )
    fig.update_yaxes(showgrid=False)
    return fig


def build_cluster_distribution(
    df: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Vertical bar chart showing exact customer count per cluster."""
    t = get_theme(theme_mode)
    counts = (
        df.groupby(["Cluster", "Segment"], as_index=False)
        .size()
        .rename(columns={"size": "Customers"})
        .sort_values("Cluster")
    )
    counts["Share"] = counts["Customers"] / len(df)
    counts["Label"] = counts.apply(
        lambda r: f"{r['Customers']:,} ({r['Share']:.1%})", axis=1
    )
    fig = px.bar(
        counts,
        x="Segment",
        y="Customers",
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
        text="Label",
    )
    fig.update_traces(
        marker_cornerradius=8,
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=11.5, color=t["text_secondary"]),
        hovertemplate="<b>%{x}</b><br>Customers: %{y:,}<extra></extra>",
    )
    max_val = float(counts["Customers"].max()) if len(counts) else 1.0
    fig.update_layout(xaxis_title="", yaxis_title="Customers", bargap=0.42)
    fig.update_yaxes(range=[0, max_val * 1.24])
    return fig


def build_profile_radar(
    means: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Polar radar chart comparing normalized segment profiles (1.0 = highest)."""
    t = get_theme(theme_mode)
    scaled = means[RADAR_AXES] / means[RADAR_AXES].max().replace(0, 1)
    short_radar_labels = {
        "Income": "Income",
        "Total_Spending": "Spending",
        "NumWebPurchases": "Web",
        "NumStorePurchases": "Store",
        "Total_Children": "Children",
        "Response": "Response",
    }
    theta_labels = [short_radar_labels.get(a, FEATURE_LABELS.get(a, a)) for a in RADAR_AXES]

    fig = go.Figure()
    for seg in bundle.segment_order:
        if seg not in scaled.index:
            continue
        vals = scaled.loc[seg].tolist()
        color = bundle.color_map[seg]
        fig.add_scatterpolar(
            r=vals + vals[:1],
            theta=theta_labels + theta_labels[:1],
            name=seg,
            line=dict(color=color, width=2.3),
            fill="toself",
            fillcolor=hex_to_rgba(color, 0.10),
            hovertemplate=f"<b>{seg}</b><br>%{{theta}}: %{{r:.2f}}x max<extra></extra>",
        )
    fig.update_layout(
        margin=dict(l=48, r=48, t=34, b=66),
        polar=dict(
            domain=dict(x=[0.14, 0.86], y=[0.06, 0.90]),
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True,
                range=[0, 1.08],
                gridcolor=t["grid"],
                linecolor=t["border"],
                tickfont=dict(color=t["text_muted"], size=9.5),
            ),
            angularaxis=dict(
                gridcolor=t["grid"],
                linecolor=t["border"],
                tickfont=dict(color=t["text_secondary"], size=11),
            ),
        ),
    )
    return fig


def build_profile_heatmap(
    means: pd.DataFrame, theme_mode: str = "light", mobile: bool = False
) -> go.Figure:
    """Heatmap comparing average feature values with row-wise Z-score coloring."""
    table = means.T.copy()
    table.index = [FEATURE_LABELS.get(idx, idx) for idx in table.index]
    row_std = table.std(axis=1).replace(0, 1)
    z = table.sub(table.mean(axis=1), axis=0).div(row_std, axis=0)

    scale = (
        [[0.0, "#1E3A8A"], [0.5, "#1E293B"], [1.0, "#B45309"]]
        if theme_mode == "dark"
        else [[0.0, "#DBEAFE"], [0.5, "#F8FAFC"], [1.0, "#FDE68A"]]
    )
    text_color = "#F1F5F9" if theme_mode == "dark" else "#0F172A"

    fig = px.imshow(z, color_continuous_scale=scale, aspect="auto")
    fig.update_traces(
        text=table.round(2).values,
        texttemplate=None if mobile else "%{text:,.2f}",
        textfont=dict(size=10.5, color=text_color),
        hovertemplate="<b>%{y}</b><br>%{x}<br>Average: %{text:,.2f}<br>Z-score: %{z:+.2f}<extra></extra>",
    )
    fig.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="")
    fig.update_xaxes(automargin=True, tickangle=-22)
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def build_feature_boxplot(
    df: pd.DataFrame, feat: str, bundle: ModelBundle
) -> go.Figure:
    """Distribution box plot across segments for the selected numeric feature."""
    fig = px.box(
        df,
        x="Segment",
        y=feat,
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
    )
    fig.update_layout(xaxis_title="", yaxis_title=FEATURE_LABELS.get(feat, feat))
    return fig


def build_neighbor_bar(
    match_df: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light"
) -> go.Figure:
    """Horizontal bar showing share of the 15 nearest neighbors in each segment."""
    t = get_theme(theme_mode)
    fig = px.bar(
        match_df,
        x="Share",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=bundle.color_map,
        text=match_df["Share"].map(lambda v: f"{v:.0%}"),
    )
    fig.update_traces(
        marker_cornerradius=8,
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=11.5, color=t["text_secondary"]),
        hovertemplate="<b>%{y}</b><br>Neighbor Share: %{x:.1%}<extra></extra>",
    )
    max_val = max(float(match_df["Share"].max()), 0.1)
    fig.update_layout(xaxis_title="", yaxis_title="", xaxis_tickformat=".0%", bargap=0.35)
    fig.update_xaxes(showgrid=True, gridcolor=t["grid"], range=[0, min(1.25, max_val * 1.28)])
    fig.update_yaxes(showgrid=False)
    return fig


def build_prediction_position_scatter(
    df: pd.DataFrame,
    row: dict,
    bundle: ModelBundle,
    theme_mode: str = "light",
) -> go.Figure:
    """Highlight where the predicted customer sits relative to all existing customers."""
    t = get_theme(theme_mode)
    fig = px.scatter(
        df,
        x="Total_Spending",
        y="Income",
        color="Segment",
        color_discrete_map=bundle.color_map,
        category_orders={"Segment": bundle.segment_order},
        opacity=0.28,
    )
    fig.update_traces(marker=dict(size=5.5, line=dict(width=0)))
    fig.add_scatter(
        x=[row["Total_Spending"]],
        y=[row["Income"]],
        mode="markers",
        name="This Customer",
        marker=dict(
            symbol="star",
            size=20,
            color="#EF4444",
            line=dict(width=1.8, color=t["surface"]),
        ),
        hovertemplate=(
            "<b>Predicted Customer</b><br>"
            "Spending: $%{x:,.0f}<br>Income: $%{y:,.0f}<extra></extra>"
        ),
    )
    fig.update_layout(xaxis_title="Total Spending ($)", yaxis_title="Annual Income ($)")
    fig.update_xaxes(showgrid=True, gridcolor=t["grid"], tickprefix="$")
    fig.update_yaxes(tickprefix="$")
    return fig
