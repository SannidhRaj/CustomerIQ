"""Reusable SaaS UI components: sidebar, top header, KPI cards, filters, and segment cards."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from src.config import (
    NAV_ITEMS,
    SEGMENT_ACTIONS,
    SEGMENT_COLORS,
    get_theme,
    hex_to_rgba,
)
from src.data import (
    ModelBundle,
    apply_filters,
    build_notifications,
    count_active_filters,
)

# Crisp Lucide-style inline SVG icons
ICONS = {
    "users": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "dollar": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="2" x2="12" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "bag": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    "trending": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "database": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/></svg>',
    "columns": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/><path d="M15 3v18"/></svg>',
    "alert": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "hash": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/><line x1="10" y1="3" x2="8" y2="21"/><line x1="16" y1="3" x2="14" y2="21"/></svg>',
    "brand": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5" stroke-opacity="0.45"/><path d="M12 3.5A8.5 8.5 0 0 1 20.5 12H12V3.5Z" fill="#FFFFFF" fill-opacity="0.88" stroke="none"/><circle cx="12" cy="12" r="3" fill="#2563EB" stroke="#FFFFFF" stroke-width="1.6"/></svg>',
    "sparkle": '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3B82F6" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3z"/><path d="M19 4v3"/><path d="M17.5 5.5h3"/></svg>',
}


def _render_html(markup: str) -> None:
    """Render HTML cleanly without Markdown 4-space code-block misinterpretation."""
    compact = "".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def render_sidebar(bundle: ModelBundle) -> str:
    """Render fixed dark navy sidebar with branding, nav links, and user profile."""
    if "page" not in st.session_state:
        st.session_state["page"] = "Overview"

    with st.sidebar:
        _render_html(
            f"""
            <div class="ciq-brand">
                <div class="ciq-brand-logo">{ICONS['brand']}</div>
                <div class="ciq-brand-text">
                    <div class="ciq-brand-title">CustomerIQ</div>
                    <div class="ciq-brand-tagline">Know &middot; Segment &middot; Grow</div>
                </div>
            </div>
            <div class="ciq-nav-label">Analytics</div>
            """
        )

        for key, label, icon in NAV_ITEMS:
            is_active = st.session_state["page"] == key
            if st.button(
                label,
                icon=icon,
                key=f"nav_{key}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                st.session_state["page"] = key
                st.rerun()

        _render_html(
            f"""
            <div class="ciq-sidebar-meta">
                <div class="ciq-sidebar-meta-title">Active Model</div>
                <div class="ciq-sidebar-stat"><span>Algorithm</span><span>Ward + PCA</span></div>
                <div class="ciq-sidebar-stat"><span>Clusters</span><span>{len(bundle.names)} Segments</span></div>
                <div class="ciq-sidebar-stat"><span>Dataset</span><span>{len(bundle.df):,} rows</span></div>
            </div>
            <div class="ciq-sidebar-spacer"></div>
            <div class="ciq-user-card">
                <div class="ciq-avatar">
                    SR
                    <span class="ciq-avatar-dot"></span>
                </div>
                <div class="ciq-user-info">
                    <div class="ciq-user-name">Sannidh Raj</div>
                    <div class="ciq-user-role">
                        <span>Analyst</span>
                        <span>&middot;</span>
                        <span class="ciq-online-pill"><span class="ciq-online-dot"></span>Online</span>
                    </div>
                </div>
            </div>
            """
        )

    return st.session_state["page"]


def render_top_header(bundle: ModelBundle, active_view: pd.DataFrame) -> tuple[str, str]:
    """Render top SaaS header with global search, period selector, notifications, and theme toggle."""
    if "theme" not in st.session_state:
        st.session_state["theme"] = "light"
    if "global_search" not in st.session_state:
        st.session_state["global_search"] = ""
    if "period_filter" not in st.session_state:
        st.session_state["period_filter"] = bundle.period_options[0]

    with st.container(key="ciq_topbar"):
        c_search, c_period, c_notif, c_theme = st.columns(
            [4.8, 1.85, 0.85, 1.05], gap="small"
        )
        with c_search:
            search_query = st.text_input(
                "Search",
                placeholder="Search segments, education, marital status, or cluster #...",
                label_visibility="collapsed",
                key="global_search",
            )
        with c_period:
            period = st.selectbox(
                "Analysis Period",
                options=bundle.period_options,
                label_visibility="collapsed",
                key="period_filter",
                help="Filter by customer enrollment period (Dt_Customer)",
            )
        with c_notif:
            alerts = build_notifications(bundle, active_view)
            with st.popover(
                f"{len(alerts)}",
                icon=":material/notifications:",
                width="stretch",
                help="Data-driven alerts & insights",
            ):
                items_html = "".join(
                    f"""
                    <div class="ciq-notif-item {a['tone']}">
                        <div class="ciq-notif-title">{a['title']}</div>
                        <div class="ciq-notif-detail">{a['detail']}</div>
                    </div>
                    """
                    for a in alerts
                )
                _render_html(
                    f'<div class="ciq-notif-header">Notifications ({len(alerts)})</div>{items_html}'
                )
        with c_theme:
            is_dark = st.session_state["theme"] == "dark"
            btn_label = "Light" if is_dark else "Dark"
            btn_icon = ":material/light_mode:" if is_dark else ":material/dark_mode:"
            if st.button(
                btn_label,
                icon=btn_icon,
                key="theme_toggle_btn",
                width="stretch",
                help="Switch between Light and Dark theme",
            ):
                st.session_state["theme"] = "light" if is_dark else "dark"
                st.rerun()

    return search_query, period


def render_page_heading(title: str, subtitle: str, badge_text: str = "") -> None:
    """Render clean SaaS page header with optional live status badge."""
    badge_html = (
        f'<div class="ciq-head-badge"><span class="ciq-head-badge-dot"></span>{badge_text}</div>'
        if badge_text
        else ""
    )
    _render_html(
        f"""
        <div class="ciq-page-head">
            <div>
                <h1 class="ciq-page-title">{title}</h1>
                <p class="ciq-page-sub">{subtitle}</p>
            </div>
            {badge_html}
        </div>
        """
    )


def render_kpi_cards(items: list[dict], theme_mode: str = "light") -> None:
    """Render responsive 4-column SaaS KPI card grid."""
    _ = get_theme(theme_mode)
    cards_html = []
    for item in items:
        accent = item["accent"]
        icon_bg = hex_to_rgba(accent, 0.14 if theme_mode == "dark" else 0.11)
        icon_svg = ICONS[item["icon"]].format(c=accent)
        tone = item.get("badge_tone", "neu")
        badge_html = (
            f'<span class="ciq-kpi-badge {tone}">{item["badge"]}</span>'
            if item.get("badge")
            else ""
        )
        cards_html.append(
            f"""
            <div class="ciq-kpi-card" style="--card-accent:{accent};">
                <div class="ciq-kpi-top">
                    <span class="ciq-kpi-label">{item['label']}</span>
                    <span class="ciq-kpi-icon" style="background:{icon_bg};">{icon_svg}</span>
                </div>
                <div class="ciq-kpi-value">{item['value']}</div>
                <div class="ciq-kpi-footer">
                    <span class="ciq-kpi-sub">{item.get('sub', '')}</span>
                    {badge_html}
                </div>
            </div>
            """
        )
    _render_html(f'<div class="ciq-kpi-grid">{"".join(cards_html)}</div>')


def _reset_filter_state(prefix: str, defaults: dict) -> None:
    """Reset all filter widget keys plus top-bar search/period to defaults."""
    for field, val in defaults.items():
        st.session_state[f"{prefix}_{field}"] = val
    st.session_state["global_search"] = ""
    st.session_state["period_filter"] = "All Time"


def render_filter_panel(
    bundle: ModelBundle, base_df: pd.DataFrame, prefix: str
) -> pd.DataFrame:
    """Render expandable multi-criteria filter panel with Reset Filters button."""
    full = bundle.df
    marital_col = "Marital_Status" if bundle.has_marital_status else "Living_With"
    marital_label = "Marital Status" if bundle.has_marital_status else "Living With"

    age_min, age_max = int(full["Age"].min()), int(full["Age"].max())
    inc_min, inc_max = int(np.floor(full["Income"].min())), int(np.ceil(full["Income"].max()))
    sp_min, sp_max = int(full["Total_Spending"].min()), int(full["Total_Spending"].max())
    edu_options = sorted(full["Education"].unique().tolist())
    marital_options = sorted(full[marital_col].astype(str).unique().tolist())

    defaults = {
        "age": (age_min, age_max),
        "income": (inc_min, inc_max),
        "spending": (sp_min, sp_max),
        "segments": list(bundle.segment_order),
        "response": "All",
        "education": edu_options,
        "marital": marital_options,
    }

    # Ensure session keys exist cleanly before rendering widgets
    for field, val in defaults.items():
        key = f"{prefix}_{field}"
        if key not in st.session_state:
            st.session_state[key] = val

    active_count = count_active_filters(
        bundle,
        age_range=st.session_state[f"{prefix}_age"],
        income_range=st.session_state[f"{prefix}_income"],
        spending_range=st.session_state[f"{prefix}_spending"],
        segments=st.session_state[f"{prefix}_segments"],
        response_filter=st.session_state[f"{prefix}_response"],
        educations=st.session_state[f"{prefix}_education"],
        marital_values=st.session_state[f"{prefix}_marital"],
        marital_col=marital_col,
    )
    exp_label = (
        f"Filters  ·  {active_count} active" if active_count > 0 else "Filters"
    )

    with st.expander(exp_label, expanded=False, icon=":material/tune:"):
        r1a, r1b, r1c = st.columns(3, gap="medium")
        age_val = r1a.slider(
            "Age Range",
            min_value=age_min,
            max_value=age_max,
            key=f"{prefix}_age",
        )
        inc_val = r1b.slider(
            "Income Range ($)",
            min_value=inc_min,
            max_value=inc_max,
            step=500,
            format="$%d",
            key=f"{prefix}_income",
        )
        sp_val = r1c.slider(
            "Spending Range ($)",
            min_value=sp_min,
            max_value=sp_max,
            step=25,
            format="$%d",
            key=f"{prefix}_spending",
        )

        # Wide row for Customer Segment so pill tags never clip
        r2a, r2b = st.columns([3.0, 1.0], gap="medium")
        seg_val = r2a.multiselect(
            "Customer Segment",
            options=bundle.segment_order,
            key=f"{prefix}_segments",
        )
        resp_val = r2b.selectbox(
            "Campaign Response",
            options=["All", "Accepted", "Not Accepted"],
            key=f"{prefix}_response",
        )

        r3a, r3b, r3c = st.columns([1.8, 2.0, 0.9], gap="medium", vertical_alignment="bottom")
        edu_val = r3a.multiselect(
            "Education",
            options=edu_options,
            key=f"{prefix}_education",
        )
        mar_val = r3b.multiselect(
            marital_label,
            options=marital_options,
            key=f"{prefix}_marital",
        )
        with r3c:
            st.button(
                "Reset Filters",
                icon=":material/restart_alt:",
                key=f"{prefix}_reset_btn",
                width="stretch",
                on_click=_reset_filter_state,
                args=(prefix, defaults),
            )

    filtered = apply_filters(
        base_df,
        age_range=age_val,
        income_range=inc_val,
        spending_range=sp_val,
        segments=seg_val,
        response_filter=resp_val,
        educations=edu_val,
        marital_values=mar_val,
        marital_col=marital_col,
    )
    return filtered


def render_segment_cards(df: pd.DataFrame, bundle: ModelBundle, theme_mode: str = "light") -> None:
    """Render 5 segment profile summary cards with key live stats and actions."""
    total = len(df)
    cards = []
    for cluster_id in sorted(bundle.names):
        color = SEGMENT_COLORS[cluster_id]
        pill_bg = hex_to_rgba(color, 0.16 if theme_mode == "dark" else 0.12)
        sub = df[df["Cluster"] == cluster_id]
        n = len(sub)
        share = (n / total) if total else 0.0
        avg_inc = sub["Income"].mean() if n else 0.0
        avg_sp = sub["Total_Spending"].mean() if n else 0.0
        resp = sub["Response"].mean() if n else 0.0
        cards.append(
            f"""
            <div class="ciq-seg-card" style="--card-accent:{color};">
                <span class="ciq-seg-pill" style="background:{pill_bg};color:{color};">Cluster {cluster_id}</span>
                <div class="ciq-seg-name">{bundle.names[cluster_id]}</div>
                <div class="ciq-seg-count">{n:,}</div>
                <div class="ciq-seg-share">{share:.1%} of customers</div>
                <div class="ciq-seg-metrics">
                    <div>
                        <div class="ciq-seg-m-label">Avg Inc</div>
                        <div class="ciq-seg-m-val">${avg_inc/1000:.1f}K</div>
                    </div>
                    <div>
                        <div class="ciq-seg-m-label">Avg Spend</div>
                        <div class="ciq-seg-m-val">${avg_sp:,.0f}</div>
                    </div>
                    <div>
                        <div class="ciq-seg-m-label">Response</div>
                        <div class="ciq-seg-m-val">{resp:.1%}</div>
                    </div>
                </div>
                <div class="ciq-seg-action">{SEGMENT_ACTIONS[cluster_id]}</div>
            </div>
            """
        )
    _render_html(f'<div class="ciq-seg-grid">{"".join(cards)}</div>')


def render_footer(bundle: ModelBundle) -> None:
    """Render subtle SaaS footer strip."""
    _render_html(
        f"""
        <div class="ciq-footer">
            <span><strong>CustomerIQ</strong> &middot; Know &middot; Segment &middot; Grow</span>
            <span>Agglomerative Clustering (k=5, Ward) &middot; PCA (3D) &middot; {len(bundle.df):,} real records</span>
        </div>
        """
    )
