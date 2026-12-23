from datetime import datetime, timedelta, timezone
from html import escape
from json import dumps
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1  # ensure st.components.v1 is registered
from streamlit import config as st_config
from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path(__file__).resolve().parent.parent / "Data" / "processed_data.csv"

FONT_STACK = "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
PLOTLY_CONFIG = {"displayModeBar": False, "scrollZoom": False}

# Harmonious light-theme palette for the 5 customer segments
SEGMENT_PALETTE = ["#6366F1", "#0EA5E9", "#D97706", "#10B981", "#EC4899"]
SEGMENT_SOFT_BG = ["#EEF2FF", "#E0F2FE", "#FEF3C7", "#D1FAE5", "#FCE7F3"]

ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" fill="none">
  <rect width="48" height="48" rx="13" fill="#EEF2FF"/>
  <path d="M24 10 A14 14 0 0 1 37.3 19.7" stroke="#6366F1" stroke-width="5" stroke-linecap="round"/>
  <path d="M37.3 25.5 A14 14 0 0 1 28.5 37.2" stroke="#0EA5E9" stroke-width="5" stroke-linecap="round"/>
  <path d="M22.5 37.9 A14 14 0 0 1 11.2 29.8" stroke="#D97706" stroke-width="5" stroke-linecap="round"/>
  <path d="M10.1 24 A14 14 0 0 1 14.5 13.7" stroke="#10B981" stroke-width="5" stroke-linecap="round"/>
  <path d="M18.8 11.0 A14 14 0 0 1 21.8 10.2" stroke="#EC4899" stroke-width="5" stroke-linecap="round"/>
  <circle cx="24" cy="24" r="4.5" fill="#6366F1"/>
</svg>"""

BRAND_MARK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 44 44" width="30" height="30" fill="none">
  <rect width="44" height="44" rx="12" fill="#EEF2FF"/>
  <path d="M22 9 A13 13 0 0 1 34.4 18.0" stroke="#6366F1" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M34.4 23.4 A13 13 0 0 1 26.2 34.2" stroke="#0EA5E9" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M20.6 34.9 A13 13 0 0 1 10.1 27.4" stroke="#D97706" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M9.1 22 A13 13 0 0 1 13.2 12.5" stroke="#10B981" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M17.2 10.0 A13 13 0 0 1 20.0 9.2" stroke="#EC4899" stroke-width="4.6" stroke-linecap="round"/>
  <circle cx="22" cy="22" r="4.0" fill="#6366F1"/>
</svg>"""

def svg_data_img(svg: str, size: int) -> str:
    """Encode inline SVG as a data-URI <img> so Streamlit's HTML sanitizer preserves it cleanly."""
    encoded = quote(svg.strip(), safe="")
    return f'<img src="data:image/svg+xml;charset=utf-8,{encoded}" width="{size}" height="{size}" alt="" style="display:block;">'


def kpi_icon_img(path_markup: str, stroke_color: str) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'fill="none" stroke="{stroke_color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f"{path_markup}</svg>"
    )
    return svg_data_img(svg, 18)


KPI_ICON_PATHS = {
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "wallet": '<path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/>',
    "bag": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "spark": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "table": '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>',
    "cols": '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M12 3v18"/>',
    "check": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
}

CATS = ["Education", "Living_With"]
CHANNELS = {
    "NumWebPurchases": "Web",
    "NumCatalogPurchases": "Catalog",
    "NumStorePurchases": "Store",
    "NumDealsPurchases": "Deals",
}
PROFILE_FEATS = [
    "Income",
    "Total_Spending",
    "Age",
    "Total_Children",
    "Recency",
    "NumWebPurchases",
    "NumCatalogPurchases",
    "NumStorePurchases",
    "NumWebVisitsMonth",
    "Response",
]
FEAT_LABELS = {
    "Income": "Annual income ($)",
    "Total_Spending": "Total spending ($)",
    "Age": "Age (years)",
    "Total_Children": "Children at home",
    "Recency": "Recency (days)",
    "NumWebPurchases": "Web purchases",
    "NumCatalogPurchases": "Catalog purchases",
    "NumStorePurchases": "Store purchases",
    "NumWebVisitsMonth": "Web visits / month",
    "Response": "Campaign response",
    "Customer_Tenure_Days": "Tenure (days)",
    "NumDealsPurchases": "Deal purchases",
    "Complain": "Complaints",
}

NAV_ITEMS = [
    ("Overview", "Overview", ":material/dashboard:"),
    ("Customer Segments", "Customer Segments", ":material/groups:"),
    ("Predict", "Predict", ":material/person_search:"),
    ("Dataset Explorer", "Dataset Explorer", ":material/dataset:"),
]

st.set_page_config(
    page_title="CustomerIQ — Customer Analytics",
    page_icon=ICON_SVG,
    layout="wide",
    initial_sidebar_state="collapsed",
)


# Used only when .streamlit/config.toml was not loaded. Without it a dark-mode
# computer draws white labels on this light page, so they cannot be read.
LIGHT_THEME = {
    "theme.base": 'light',
    "theme.primaryColor": '#4F46E5',
    "theme.backgroundColor": '#F8FAFC',
    "theme.secondaryBackgroundColor": '#FFFFFF',
    "theme.textColor": '#0F172A',
    "theme.linkColor": '#4338CA',
    "theme.borderColor": '#E2E8F0',
    "theme.font": "'Plus Jakarta Sans':https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap, sans-serif",
    "theme.headingFont": "'Plus Jakarta Sans':https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&display=swap, sans-serif",
    "theme.baseFontSize": 15,
    "theme.baseRadius": '0.875rem',
    "theme.buttonRadius": '0.625rem',
    "theme.showWidgetBorder": True,
    "theme.dataframeBorderColor": '#E2E8F0',
    "theme.dataframeHeaderBackgroundColor": '#F8FAFC',
}
if st_config.get_option("theme.base") != "light":
    for option, value in LIGHT_THEME.items():
        st_config.set_option(option, value)
    st.rerun()


def inject_light_glass_styles() -> None:
    st.html(
        """<style>
        html, body, .stApp, button, input, select, textarea {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif !important;
            text-rendering: optimizeLegibility;
        }
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        body,
        .stApp,
        [class*="st-key-card_"],
        .ciq-kpi-card,
        .ciq-seg-card,
        .ciq-page-banner,
        h1, h2, h3, h4,
        [data-testid="stDataFrame"],
        [data-testid="stPlotlyChart"],
        [data-testid="stIFrame"] {
            user-select: none;
            -webkit-user-select: none;
            -ms-user-select: none;
        }
        input,
        textarea,
        [contenteditable="true"],
        input *,
        textarea *,
        [contenteditable="true"] * {
            user-select: text !important;
            -webkit-user-select: text !important;
            -ms-user-select: text !important;
        }
        /* Hide sidebar completely and prevent stHeader from blocking top navbar clicks */
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }
        [data-testid="stHeader"] {
            background: transparent !important;
            pointer-events: none !important;
            height: 2.25rem !important;
        }
        [data-testid="stToolbar"] {
            pointer-events: auto !important;
        }
        .block-container {
            max-width: 1360px;
            padding-top: 0.75rem;
            padding-bottom: 2.5rem;
        }

        /* Floating Glassmorphism Top Navbar — sits above header pointer layer */
        .st-key-top_navbar {
            position: sticky;
            top: 0.65rem;
            z-index: 999995 !important;
            pointer-events: auto !important;
            margin: 0 auto 1.15rem auto;
            padding: 0.42rem 0.6rem 0.42rem 0.85rem;
            width: fit-content;
            max-width: 100%;
            background: #FFFFFF;
            border: 1px solid rgba(226, 232, 240, 0.9);
            border-radius: 999px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
            gap: 0.4rem !important;
        }
        .ciq-nav-brand {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding-right: 0.7rem;
            margin-right: 0.2rem;
            border-right: 1px solid #E2E8F0;
            white-space: nowrap;
        }
        .ciq-nav-brand-text {
            font-size: 1rem;
            font-weight: 600;
            letter-spacing: -0.02em;
            color: #0F172A;
        }
        .ciq-nav-brand-text span {
            color: #4F46E5;
        }

        /* Oval / Pill Cutout Active Indicator inside Glass Navbar */
        .st-key-top_navbar button {
            position: relative;
            z-index: 2;
            border-radius: 999px !important;
            padding: 0.44rem 1.05rem !important;
            font-size: 0.86rem !important;
            font-weight: 500 !important;
            border: 1px solid transparent !important;
            transition: background-color 0.12s ease !important;
            white-space: nowrap !important;
            cursor: pointer !important;
        }
        .st-key-top_navbar button[kind="tertiary"] {
            background: transparent !important;
            color: #475569 !important;
        }
        .st-key-top_navbar button[kind="tertiary"]:hover {
            background: rgba(15, 23, 42, 0.06) !important;
            color: #0F172A !important;
        }
        .st-key-top_navbar button[kind="primary"] {
            background: #0F172A !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
            border: 1px solid #0F172A !important;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
        }
        .st-key-top_navbar button[kind="primary"] * {
            color: #FFFFFF !important;
        }
        .st-key-top_navbar button[kind="primary"]:hover {
            background: #1E293B !important;
        }

        /* Light-theme secondary action & filter popover buttons (Cohort filters, Reset filters) */
        [data-testid="stButton"] button[kind="secondary"],
        [data-testid="stPopover"] button {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 10px !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
            font-weight: 500 !important;
            transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.12s ease, box-shadow 0.15s ease !important;
        }
        [data-testid="stButton"] button[kind="secondary"] *,
        [data-testid="stPopover"] button * {
            color: #0F172A !important;
        }
        [data-testid="stButton"] button[kind="secondary"]:hover,
        [data-testid="stPopover"] button:hover {
            background-color: #F1F5F9 !important;
            border-color: #CBD5E1 !important;
            color: #0F172A !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06) !important;
        }

        /* Cards (targeted by container key, works on current Streamlit) */
        [class*="st-key-card_"], [data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0 !important;
            border-radius: 20px !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
        }
        .ciq-head { border-left: 4px solid #4F46E5; padding-left: 0.7rem; }
        .ciq-head h3 {
            margin: 0; padding: 0; font-size: 1.1rem; font-weight: 700;
            line-height: 1.35; color: #0F172A; letter-spacing: -0.01em;
        }
        .ciq-head p { margin: 0.15rem 0 0; font-size: 0.85rem; line-height: 1.45; color: #475569; }

        /* Ranked list under the distribution ring */
        .ciq-share {
            display: grid; grid-template-columns: 12px 1fr auto 3.8rem;
            align-items: center; column-gap: 0.6rem; row-gap: 0.3rem; padding: 0.42rem 0;
        }
        .ciq-dot { width: 12px; height: 12px; border-radius: 50%; }
        .ciq-share-name { font-size: 0.88rem; font-weight: 600; color: #0F172A; }
        .ciq-share-num { font-size: 0.85rem; color: #475569; font-variant-numeric: tabular-nums; }
        .ciq-share-pct { font-size: 0.9rem; font-weight: 800; text-align: right; font-variant-numeric: tabular-nums; }
        .ciq-share-track { grid-column: 2 / -1; height: 6px; border-radius: 99px; background: #F1F5F9; }
        .ciq-share-track i { display: block; height: 100%; border-radius: 99px; }

        /* Buttons outside navbar */
        .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
            border-radius: 10px;
            font-weight: 500;
            transition: transform 0.12s ease, box-shadow 0.15s ease;
        }
        .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.18);
        }

        /* KPI cards */
        .ciq-kpi-card {
            position: relative;
            overflow: hidden;
            background: linear-gradient(140deg, var(--soft, #FFFFFF) 0%, #FFFFFF 75%);
            border: 1px solid #E2E8F0;
            border-radius: 24px;
            padding: 1.15rem 1.2rem;
            height: 100%;
            box-sizing: border-box;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            display: flex;
            flex-direction: column;
            gap: 0.45rem;
        }
        .ciq-kpi-top { display: flex; align-items: center; justify-content: space-between; gap: 0.65rem; flex-wrap: wrap; }
        .ciq-kpi-head { display: flex; align-items: center; gap: 0.65rem; }
        .ciq-kpi-label { font-size: 0.86rem; font-weight: 700; color: #334155; }
        .ciq-kpi-icon {
            width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
            display: inline-flex; align-items: center; justify-content: center;
        }
        .ciq-kpi-mark { position: absolute; right: -14px; bottom: -16px; opacity: 0.12; }
        .ciq-kpi-value {
            font-size: 1.85rem; font-weight: 800; color: #0F172A; line-height: 1.2;
            letter-spacing: -0.02em; font-variant-numeric: tabular-nums;
        }
        .ciq-kpi-sub { font-size: 0.82rem; color: #475569; line-height: 1.45; }

        .ciq-kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 1rem; }

        /* Page Header Banner */
        .ciq-page-banner {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.05rem 1.35rem;
            margin-bottom: 0.35rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.75rem;
        }
        .ciq-page-title {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 800;
            color: #0F172A;
            letter-spacing: -0.02em;
            line-height: 1.3;
        }
        .ciq-page-sub {
            margin: 0.22rem 0 0;
            font-size: 0.92rem;
            font-weight: 500;
            color: #475569;
        }
        .ciq-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            background: #EEF2FF;
            color: #4338CA;
            border: 1px solid #E0E7FF;
            padding: 0.32rem 0.75rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 500;
        }

        /* Segment Profile Cards (Light Theme) */
        .ciq-seg-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.1rem 1.15rem;
            height: 100%;
            box-sizing: border-box;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.035);
            display: flex;
            flex-direction: column;
            gap: 0.65rem;
        }
        .ciq-seg-tag {
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
            width: fit-content;
        }
        .ciq-seg-name {
            font-size: 0.96rem;
            font-weight: 600;
            color: #0F172A;
            line-height: 1.35;
            min-height: 2.6rem;
        }
        .ciq-seg-stat-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.55rem;
            padding: 0.55rem 0;
            border-top: 1px solid #F1F5F9;
            border-bottom: 1px solid #F1F5F9;
        }
        .ciq-seg-stat-lbl {
            font-size: 0.7rem;
            color: #64748B;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .ciq-seg-stat-val {
            font-size: 0.95rem;
            color: #0F172A;
            font-weight: 600;
            font-variant-numeric: tabular-nums;
        }

        /* Responsive Mobile Navbar & Layout */
        @media (max-width: 380px) {
            .st-key-top_navbar button [data-testid="stIconMaterial"] { display: none; }
        }
        @media (max-width: 768px) {
            /* Brand on its own row, then the four tabs as an even 2 x 2 grid */
            .st-key-top_navbar {
                position: static;
                display: grid !important;
                grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
                width: 100%;
                border-radius: 20px;
                padding: 0.6rem;
                gap: 0.4rem !important;
            }
            .st-key-top_navbar > div { width: 100% !important; min-width: 0; }
            .st-key-top_navbar > div:first-child { grid-column: 1 / -1; }
            .st-key-top_navbar .stButton, .st-key-top_navbar button { width: 100% !important; }
            .ciq-nav-brand {
                display: flex;
                justify-content: center;
                border-right: none;
                border-bottom: 1px solid #E2E8F0;
                margin: 0;
                padding: 0 0 0.5rem;
            }
            .st-key-top_navbar button p { white-space: normal; line-height: 1.2; }
            .st-key-top_navbar button {
                justify-content: center;
                min-height: 2.6rem;
                padding: 0.4rem 0.3rem !important;
                font-size: 0.8rem !important;
            }
            .ciq-page-banner {
                padding: 0.9rem 1rem;
            }
            .ciq-page-title {
                font-size: 1.3rem;
            }
            .ciq-kpi-grid { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0.6rem; }
            .ciq-kpi-grid > :last-child:nth-child(odd) { grid-column: 1 / -1; }
            .ciq-kpi-grid .ciq-kpi-card { padding: 0.8rem; border-radius: 20px; gap: 0.35rem; }
            .ciq-kpi-grid .ciq-kpi-head { gap: 0.45rem; }
            .ciq-kpi-grid .ciq-kpi-icon { width: 32px; height: 32px; }
            .ciq-kpi-grid .ciq-kpi-label { font-size: 0.76rem; line-height: 1.25; }
            .ciq-kpi-grid .ciq-kpi-value { font-size: 1.35rem; }
            .ciq-kpi-grid .ciq-kpi-sub { font-size: 0.72rem; }
        }
        </style>"""
    )


def inject_content_protection() -> None:
    """Disable copy, cut, paste, context menu, and copy shortcuts outside form inputs."""
    st.components.v1.html(
        """<script>
        (function () {
            try {
                const doc = window.parent.document;
                if (!doc || doc.__ciqProtectionBound) return;
                doc.__ciqProtectionBound = true;

                const isEditable = (el) => {
                    if (!el || el.nodeType !== 1) return false;
                    const tag = el.tagName;
                    if (tag === "INPUT" || tag === "TEXTAREA" || el.isContentEditable) return true;
                    return Boolean(el.closest && el.closest('input, textarea, [contenteditable="true"]'));
                };

                for (const evt of ["copy", "cut", "paste", "contextmenu", "selectstart"]) {
                    doc.addEventListener(
                        evt,
                        (e) => {
                            if (!isEditable(e.target)) {
                                e.preventDefault();
                            }
                        },
                        true
                    );
                }

                doc.addEventListener(
                    "keydown",
                    (e) => {
                        if (isEditable(e.target)) return;
                        if (!(e.ctrlKey || e.metaKey)) return;
                        const k = (e.key || "").toLowerCase();
                        if (e.ctrlKey && (k === "c" || k === "x" || k === "u" || k === "s" || k === "a")) {
                            e.preventDefault();
                        } else if (e.metaKey && (k === "c" || k === "x" || k === "a")) {
                            e.preventDefault();
                        }
                    },
                    true
                );
            } catch (_err) {}
        })();
        </script>""",
        height=0,
    )


def derive_segment_metadata(df: pd.DataFrame) -> tuple[dict[int, str], dict[int, str]]:
    """Derive human-readable segment names and strategies from computed cluster statistics."""
    overall_spend = float(df["Total_Spending"].mean())
    names: dict[int, str] = {}
    actions: dict[int, str] = {}

    for cid in sorted(df["Cluster"].unique()):
        sub = df[df["Cluster"] == cid]
        spend_mean = float(sub["Total_Spending"].mean())
        partner_share = float((sub["Living_With"] == "Partner").mean())
        postgrad_share = float((sub["Education"] == "PostGraduate").mean())
        deals_mean = float(sub["NumDealsPurchases"].mean())
        resp_rate = float(sub["Response"].mean())

        tier = "High spenders" if spend_mean >= overall_spend else "Budget"
        if tier == "Budget" and postgrad_share >= 0.70:
            tier = "Budget postgraduates"
        living = "with partner" if partner_share >= 0.5 else "living alone"
        names[int(cid)] = f"{tier}, {living}"

        if spend_mean >= overall_spend and partner_share >= 0.5:
            actions[int(cid)] = "Offer premium product bundles and tiered loyalty rewards."
        elif spend_mean >= overall_spend and partner_share < 0.5:
            actions[int(cid)] = "Prioritize for new campaign launches and early-access offers."
        elif postgrad_share >= 0.70 and deals_mean >= 2.8:
            actions[int(cid)] = "Promote family value packs and discount-led offers."
        elif partner_share < 0.5:
            actions[int(cid)] = "Target with compact single-person packs and digital promos."
        elif resp_rate < 0.08:
            actions[int(cid)] = "Test low-cost offers before allocating heavy campaign spend."
        else:
            actions[int(cid)] = "Engage with targeted seasonal promotions and retention nudges."

    for cid, name in list(names.items()):
        if list(names.values()).count(name) > 1:
            names[cid] = f"{name} (C{cid})"

    return names, actions


@st.cache_resource(show_spinner="Loading customer segmentation pipeline...")
def load_pipeline():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Processed dataset not found at: {DATA_PATH}")

    raw_df = pd.read_csv(DATA_PATH)
    required = {
        "Education",
        "Living_With",
        "Income",
        "Total_Spending",
        "Age",
        "Total_Children",
        "Recency",
        "Customer_Tenure_Days",
        "NumDealsPurchases",
        "NumWebPurchases",
        "NumCatalogPurchases",
        "NumStorePurchases",
        "NumWebVisitsMonth",
        "Complain",
        "Response",
    }
    missing = sorted(required - set(raw_df.columns))
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")

    X = pd.get_dummies(raw_df, columns=CATS, dtype=float)
    scaler = StandardScaler().fit(X)
    pca = PCA(n_components=3, random_state=42)
    Z = pca.fit_transform(scaler.transform(X))
    labels = AgglomerativeClustering(n_clusters=5, linkage="ward").fit_predict(Z)
    knn = KNeighborsClassifier(n_neighbors=15).fit(Z, labels)

    df_out = raw_df.copy()
    df_out["Cluster"] = labels
    df_out[["PC1", "PC2", "PC3"]] = Z
    names, actions = derive_segment_metadata(df_out)
    df_out["Segment"] = df_out["Cluster"].map(names)
    variance_pct = float(pca.explained_variance_ratio_.sum() * 100)
    return df_out, list(X.columns), scaler, pca, knn, names, actions, variance_pct


try:
    df, model_cols, scaler, pca, knn, NAMES, ACTIONS, PCA_VAR_PCT = load_pipeline()
except Exception as exc:
    st.error(f"Unable to initialize CustomerIQ pipeline: {exc}", title="Startup error")
    st.stop()

CLUSTER_IDS = sorted(NAMES)
ORDER = [NAMES[i] for i in CLUSTER_IDS]
CMAP = {NAMES[i]: SEGMENT_PALETTE[i % len(SEGMENT_PALETTE)] for i in CLUSTER_IDS}
EDUS = sorted(df["Education"].unique())
LIVES = sorted(df["Living_With"].unique())


def wrap_seg_label(name: str) -> str:
    """Wrap long segment names cleanly at the comma so horizontal y-axes never truncate."""
    return name.replace(", ", ",<br>", 1)


def style_plotly(
    fig: go.Figure,
    *,
    height: int,
    show_legend: bool = True,
    margin: dict | None = None,
    x_grid: bool = False,
    y_grid: bool = True,
) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        hovermode="closest",
        font={"family": FONT_STACK, "size": 12, "color": "#475569"},
        hoverlabel={
            "bgcolor": "#0F172A",
            "bordercolor": "#0F172A",
            "font": {"family": FONT_STACK, "size": 12, "color": "#FFFFFF"},
        },
        showlegend=show_legend,
        margin=margin or {"l": 12, "r": 18, "t": 14, "b": 24},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
            "title_text": "",
            "font": {"family": FONT_STACK, "size": 11.5, "color": "#475569"},
        },
    )
    fig.update_xaxes(
        showgrid=x_grid,
        gridcolor="#E2E8F0",
        zeroline=False,
        automargin=True,
        tickfont={"family": FONT_STACK, "size": 12, "color": "#475569"},
        title_font={"family": FONT_STACK, "size": 12, "color": "#475569"},
    )
    fig.update_yaxes(
        showgrid=y_grid,
        gridcolor="#E2E8F0",
        zeroline=False,
        automargin=True,
        tickfont={"family": FONT_STACK, "size": 12, "color": "#475569"},
        title_font={"family": FONT_STACK, "size": 12, "color": "#475569"},
    )
    return fig


def render_chart(fig: go.Figure, *, alt: str) -> None:
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG, theme=None, alt=alt)


def render_top_navbar() -> str:
    st.session_state.setdefault("active_page", "Overview")
    current = st.session_state["active_page"]

    with st.container(
        key="top_navbar",
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="center",
    ):
        st.html(
            f"""<div class="ciq-nav-brand">
                {svg_data_img(BRAND_MARK_SVG, 30)}
                <span class="ciq-nav-brand-text">Customer<span>IQ</span></span>
            </div>"""
        )
        for page_id, label, icon in NAV_ITEMS:
            is_active = current == page_id
            btn_key = f"nav_{page_id.lower().replace(' ', '_')}"
            st.button(
                label,
                icon=icon,
                key=btn_key,
                type="primary" if is_active else "tertiary",
                on_click=st.session_state.__setitem__,
                args=("active_page", page_id),
            )

    return st.session_state["active_page"]


def init_filters() -> None:
    st.session_state.setdefault("f_segments", list(ORDER))
    st.session_state.setdefault("f_education", list(EDUS))
    st.session_state.setdefault("f_living", list(LIVES))


def reset_filters() -> None:
    st.session_state["f_segments"] = list(ORDER)
    st.session_state["f_education"] = list(EDUS)
    st.session_state["f_living"] = list(LIVES)


def render_inline_filters(key_prefix: str) -> pd.DataFrame:
    """Compact light-theme filter bar placed cleanly below the top page header."""
    init_filters()
    with st.container(border=True, key="card_filters"):
        c_pop, c_reset, c_info = st.columns([0.95, 0.85, 3.2], vertical_alignment="center")
        with c_pop:
            with st.popover("Cohort filters", icon=":material/tune:", width="stretch"):
                st.multiselect(
                    "Segments",
                    ORDER,
                    key="f_segments",
                    placeholder="All segments",
                )
                st.pills(
                    "Education",
                    EDUS,
                    selection_mode="multi",
                    key="f_education",
                )
                st.pills(
                    "Living with",
                    LIVES,
                    selection_mode="multi",
                    key="f_living",
                )
        with c_reset:
            st.button(
                "Reset filters",
                icon=":material/restart_alt:",
                type="secondary",
                key=f"{key_prefix}_reset",
                on_click=reset_filters,
                width="stretch",
            )

        segs = st.session_state["f_segments"]
        edus = st.session_state["f_education"]
        lives = st.session_state["f_living"]

        active_segs = segs if segs else ORDER
        active_edus = edus if edus else EDUS
        active_lives = lives if lives else LIVES

        view = df[
            df["Segment"].isin(active_segs)
            & df["Education"].isin(active_edus)
            & df["Living_With"].isin(active_lives)
        ]

        seg_note = "All segments" if len(active_segs) == len(ORDER) else f"{len(active_segs)}/{len(ORDER)} segments"
        edu_note = "All education" if len(active_edus) == len(EDUS) else ", ".join(active_edus)
        live_note = "All households" if len(active_lives) == len(LIVES) else ", ".join(active_lives)
        with c_info:
            st.caption(f"Showing **{len(view):,}** of **{len(df):,}** customers · {seg_note} · {edu_note} · {live_note}")

    return view


def render_page_banner(title: str, subtitle: str, pill_text: str) -> None:
    st.html(
        f"""<div class="ciq-page-banner">
            <div>
                <h1 class="ciq-page-title">{escape(title)}</h1>
                <p class="ciq-page-sub">{escape(subtitle)}</p>
            </div>
            <span class="ciq-pill">{escape(pill_text)}</span>
        </div>"""
    )


def kpi_card_html(
    title: str,
    value: str,
    sub: str,
    icon_key: str,
    accent: str,
    soft_bg: str,
) -> str:
    icon_html = kpi_icon_img(KPI_ICON_PATHS[icon_key], "#FFFFFF")
    mark_html = kpi_icon_img(KPI_ICON_PATHS[icon_key], accent).replace('width="18" height="18"', 'width="92" height="92"')
    return (
        f"""<div class="ciq-kpi-card" style="--soft:{soft_bg};">
            <div class="ciq-kpi-head">
                <span class="ciq-kpi-icon" style="background:{accent};">{icon_html}</span>
                <span class="ciq-kpi-label">{escape(title)}</span>
            </div>
            <div class="ciq-kpi-value">{escape(value)}</div>
            <div class="ciq-kpi-sub">{escape(sub)}</div>
            <div class="ciq-kpi-mark">{mark_html}</div>
        </div>"""
    )


def render_kpi_grid(*cards: str) -> None:
    st.html(f'<div class="ciq-kpi-grid">{"".join(cards)}</div>')


def card_header_simple(title: str, subtitle: str) -> None:
    st.html(f'<div class="ciq-head"><h3>{escape(title)}</h3><p>{escape(subtitle)}</p></div>')


def card_header_with_toggle(
    title: str,
    subtitle: str,
    options: list[str],
    *,
    key: str,
    format_func=None,
) -> str:
    left, right = st.columns([1.45, 1.0], vertical_alignment="center")
    with left:
        card_header_simple(title, subtitle)
    with right:
        choice = st.segmented_control(
            title,
            options,
            default=options[0],
            required=True,
            key=key,
            format_func=format_func,
            label_visibility="collapsed",
        )
    return choice or options[0]


def check_non_empty(view: pd.DataFrame) -> None:
    if view.empty:
        st.warning(
            "No customers match your current filter selection. Select Reset filters above to view data.",
            title="Empty cohort",
            icon=":material/filter_alt_off:",
        )
        st.stop()


PCA_SCENE = """<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&display=swap" rel="stylesheet">
<script src="https://cdn.plot.ly/plotly-gl3d-2.35.2.min.js"></script>
<style>
  body { margin: 0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; color: #E2E8F0; }
  #box { height: 656px; display: flex; flex-direction: column; border-radius: 20px; overflow: hidden;
         background: radial-gradient(circle at 50% 40%, #1E2A5A 0%, #0B1020 70%); }
  .bar { position: relative; z-index: 20; flex-shrink: 0; pointer-events: auto;
         display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 14px; align-items: center; justify-content: center; }
  button { position: relative; z-index: 21; display: inline-flex; align-items: center; justify-content: center;
           margin: 0; transform: none; pointer-events: auto; line-height: 1.2;
           font: 700 12.5px 'Plus Jakarta Sans', system-ui, sans-serif; color: #E2E8F0; cursor: pointer;
           background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18);
           border-radius: 999px; padding: 7px 14px; }
  button:hover { background: rgba(255,255,255,.18); }
  button.on { background: #FFFFFF; color: #0B1020; }
  button i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 7px; pointer-events: none; }
  #stage { flex: 1; min-height: 0; position: relative; z-index: 1; overflow: hidden; }
  #plot { position: absolute; inset: 0; z-index: 1; }
  #tags { position: absolute; inset: 0; z-index: 2; pointer-events: none; }
  .tag { position: absolute; left: 0; top: 0; padding: 2px 9px; border-radius: 999px; white-space: nowrap;
         font-size: 12.5px; font-weight: 800; color: #FFFFFF; border: 2px solid #FFFFFF;
         text-shadow: 0 1px 2px rgba(15,23,42,.55); box-shadow: 0 2px 10px rgba(0,0,0,.55); }
  .tag.dim { opacity: .28; }
  @media (max-width: 600px) { button { font-size: 11px; padding: 6px 9px; } .bar { gap: 6px; padding: 8px; } }
</style>
<div id="box">
  <div class="bar"><button type="button" id="spin"></button><button type="button" data-view="home">Reset view</button>
    <button type="button" data-view="front">Front view</button><button type="button" data-view="top">Top view</button>
    <button type="button" data-view="side">Side view</button></div>
  <div id="stage"><div id="plot"></div><div id="tags"></div></div>
  <div class="bar" id="chips"></div>
</div>
<script>
const groups = __DATA__;
const plot = document.getElementById("plot");
if (!window.Plotly) {
  plot.textContent = "The 3D library could not load. Check your internet connection.";
} else {
  const mean = a => a.reduce((t, v) => t + v, 0) / a.length;
  const traces = [];
  groups.forEach(g => {
    const base = {type: "scatter3d", mode: "markers", x: g.x, y: g.y, z: g.z, name: g.name};
    traces.push({...base, hoverinfo: "skip", marker: {size: 9, color: g.color, opacity: 0.10}});
    traces.push({...base, customdata: g.info, marker: {size: 3.5, color: g.color, opacity: 0.55},
      hovertemplate: "<b>" + g.name + "</b><br>Income: $%{customdata[0]:,}<br>Spending: $%{customdata[1]:,}<extra></extra>"});
  });
  const centroids = groups.map(g => [mean(g.x), mean(g.y), mean(g.z)]);
  traces.push({
    type: "scatter3d",
    mode: "markers",
    name: "Centroids",
    x: centroids.map(c => c[0]),
    y: centroids.map(c => c[1]),
    z: centroids.map(c => c[2]),
    text: groups.map(g => "C" + g.id),
    marker: {
      symbol: "diamond",
      size: 10,
      color: groups.map(g => g.color),
      line: {color: "#FFFFFF", width: 2},
      opacity: 1
    },
    hovertemplate: "<b>%{text}</b> centroid<extra></extra>"
  });

  const axis = t => ({title: {text: t}, color: "#94A3B8", gridcolor: "rgba(148,163,184,.22)",
                      zeroline: false, showticklabels: false, showbackground: false, showspikes: false});
  const eyes = {home: [1.45, 1.45, 0.75], front: [0, -2.2, 0], top: [0, 0, 2.3], side: [2.2, 0, 0]};
  const camera = name => {
    // Phones get a narrow canvas, so stand further back to keep every cluster in frame
    const back = innerWidth < 600 ? 1.45 : 1;
    const [x, y, z] = eyes[name].map(v => v * back);
    // Looking straight down needs a different "up" direction, or the view comes out tilted
    return {eye: {x, y, z}, center: {x: 0, y: 0, z: 0}, up: name === "top" ? {x: 0, y: 1, z: 0} : {x: 0, y: 0, z: 1}};
  };
  const spinButton = document.getElementById("spin");
  const viewButtons = document.querySelectorAll("[data-view]");
  let isRotating = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  let visible = true, last = 0, rafId = null, plotReady = false, picked = null;

  const getScene = () => (plot && plot._fullLayout && plot._fullLayout.scene) ? plot._fullLayout.scene._scene : null;
  const getCam = () => {
    const sc = getScene();
    if (sc && typeof sc.getCamera === "function") {
      const cam = sc.getCamera();
      if (cam && cam.eye) return cam;
    }
    return (plot && plot._fullLayout && plot._fullLayout.scene) ? plot._fullLayout.scene.camera : null;
  };
  const setCamera = cam => {
    const full = (plot && plot._fullLayout) ? plot._fullLayout.scene : null;
    const sc = getScene();
    if (!full || !sc || !cam || !cam.eye) return;
    const up = cam.up || {x: 0, y: 0, z: 1};
    const center = cam.center || {x: 0, y: 0, z: 0};
    full.camera = {eye: {...cam.eye}, center: {...center}, up: {...up}, projection: {type: "perspective"}};
    if (plot.layout && plot.layout.scene) plot.layout.scene.camera = full.camera;
    sc.setViewport(full);
  };
  const label = () => {
    spinButton.textContent = isRotating ? "Pause rotation" : "Auto rotate";
    spinButton.classList.toggle("on", isRotating);
  };
  const mark = name => viewButtons.forEach(b => b.classList.toggle("on", b.dataset.view === name));
  const stopLoop = () => {
    if (rafId !== null) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  };
  const stopRotation = () => {
    isRotating = false;
    last = 0;
    label();
  };
  label();

  const tags = groups.map(g => {
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = "C" + g.id;
    tag.style.background = g.color;
    document.getElementById("tags").append(tag);
    return tag;
  });
  const transform = (m, v) => [0, 1, 2, 3].map(j => m[j] * v[0] + m[4 + j] * v[1] + m[8 + j] * v[2] + m[12 + j] * v[3]);
  const placeTags = () => {
    const sc = getScene();
    if (!sc || !sc.glplot || !sc.glplot.cameraParams || !sc.container) return;
    const cam = sc.glplot.cameraParams;
    const box = sc.container.getBoundingClientRect(), base = plot.getBoundingClientRect();
    const w = box.width, h = box.height, dx = box.left - base.left, dy = box.top - base.top;
    tags.forEach((tag, i) => {
      let p = [...centroids[i].map((v, k) => v * sc.dataScale[k]), 1];
      p = transform(cam.projection, transform(cam.view, transform(cam.model, p)));
      if (p[3] <= 0.001) {
        tag.style.visibility = "hidden";
        return;
      }
      tag.style.visibility = "visible";
      const tw = tag.offsetWidth, th = tag.offsetHeight;
      const sx = dx + (1 + p[0] / p[3]) * w / 2;
      const sy = dy + (1 - p[1] / p[3]) * h / 2;
      tag.style.transform = "translate(" + (sx - tw / 2) + "px," + (sy - th - 10) + "px)";
    });
  };

  const frame = now => {
    rafId = requestAnimationFrame(frame);
    if (!plotReady || !visible || document.visibilityState === "hidden") return;
    try {
      const sc = getScene();
      if (!sc) return;
      if (isRotating) {
        if (!last) last = now;
        if (now - last >= 33) {
          const step = Math.min(now - last, 100) * 0.00018;
          last = now;
          const cam = getCam();
          if (cam && cam.eye) {
            const eye = cam.eye;
            let r = Math.hypot(eye.x, eye.y);
            if (r < 0.05) {
              setCamera(camera("home"));
            } else {
              const a = Math.atan2(eye.y, eye.x) + step;
              setCamera({...cam, eye: {x: r * Math.cos(a), y: r * Math.sin(a), z: eye.z}});
            }
          }
        }
      }
      placeTags();
    } catch (_err) {}
  };
  const startLoop = () => {
    stopLoop();
    last = 0;
    rafId = requestAnimationFrame(frame);
  };

  const ensureOrbitReady = () => {
    const cam = getCam();
    if (!cam || !cam.eye || Math.hypot(cam.eye.x, cam.eye.y) < 0.5 || (cam.up && cam.up.z < 0.5)) {
      setCamera(camera("home"));
    }
  };

  spinButton.onclick = () => {
    isRotating = !isRotating;
    visible = true;
    last = 0;
    if (plotReady && isRotating) ensureOrbitReady();
    mark(null);
    label();
    if (plotReady) startLoop();
  };
  viewButtons.forEach(b => b.onclick = () => {
    stopRotation();
    visible = true;
    if (plotReady) setCamera(camera(b.dataset.view));
    mark(b.dataset.view);
    if (plotReady) startLoop();
  });

  // Chips: click one segment to spotlight it, click again to show all
  groups.forEach((g, i) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.innerHTML = '<i style="background:' + g.color + '"></i>';
    chip.append("C" + g.id + " " + g.name);
    chip.onclick = () => {
      picked = picked === i ? null : i;
      document.querySelectorAll("#chips button").forEach((c, k) => c.classList.toggle("on", k === picked));
      tags.forEach((t, k) => t.classList.toggle("dim", picked !== null && picked !== k));
      if (!plotReady) return;
      const opacity = groups.flatMap((_, k) => {
        const dim = picked !== null && picked !== k;
        return [dim ? 0 : 0.10, dim ? 0.06 : 0.55];
      });
      const cam = getCam();
      if (cam) setCamera(cam);
      Plotly.restyle(plot, {"marker.opacity": opacity}, opacity.map((_, k) => k));
    };
    document.getElementById("chips").append(chip);
  });

  Plotly.newPlot(plot, traces, {
    paper_bgcolor: "rgba(0,0,0,0)", showlegend: false, margin: {l: 0, r: 0, t: 0, b: 0},
    font: {family: "Plus Jakarta Sans, system-ui, sans-serif"},
    hoverlabel: {bgcolor: "#FFFFFF", font: {color: "#0F172A"}},
    scene: {xaxis: axis("PC1"), yaxis: axis("PC2"), zaxis: axis("PC3"), aspectmode: "cube",
            camera: camera("home")}
  }, {displayModeBar: false, responsive: true}).then(() => {
    plotReady = true;
    plot.on("plotly_relayout", placeTags);
    plot.addEventListener("pointerdown", () => { stopRotation(); mark(null); }, true);
    plot.addEventListener("wheel", () => { stopRotation(); mark(null); }, true);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(e => {
        visible = e[0].isIntersecting;
        if (visible) last = 0;
      }).observe(plot);
    }
    window.addEventListener("pagehide", stopLoop);
    window.addEventListener("beforeunload", stopLoop);
    if (isRotating) ensureOrbitReady();
    placeTags();
    startLoop();
  });
}
</script>"""


def pca_scene_html(view: pd.DataFrame) -> str:
    groups = []
    for cid in CLUSTER_IDS:
        sub = view[view["Cluster"] == cid]
        if sub.empty:
            continue
        groups.append(
            {
                "id": int(cid),
                "name": NAMES[cid],
                "color": CMAP[NAMES[cid]],
                "x": sub["PC1"].round(3).tolist(),
                "y": sub["PC2"].round(3).tolist(),
                "z": sub["PC3"].round(3).tolist(),
                "info": sub[["Income", "Total_Spending"]].round(0).astype(int).values.tolist(),
            }
        )
    return PCA_SCENE.replace("__DATA__", dumps(groups).replace("<", "\\u003c"))


@st.fragment
def spending_card(view) -> None:
    with st.container(border=True, key="card_spend", height="stretch"):
        spend_mode = card_header_with_toggle(
            "Spending analysis",
            "Total or per-customer spending by segment",
            ["Total", "Average"],
            key="ov_spend_mode",
        )
        agg_fn = "sum" if spend_mode == "Total" else "mean"
        spend_df = (
            view.groupby("Segment", as_index=False)["Total_Spending"]
            .agg(agg_fn)
            .round(0)
            .sort_values("Total_Spending", ascending=True)
        )
        spend_df["Label"] = spend_df["Segment"].map(wrap_seg_label)
        text_vals = [
            f"${v / 1000:,.0f}K" if (spend_mode == "Total" and v >= 1000) else f"${v:,.0f}"
            for v in spend_df["Total_Spending"]
        ]
        bar_sp = go.Figure(
            go.Bar(
                x=spend_df["Total_Spending"],
                y=spend_df["Label"],
                orientation="h",
                customdata=spend_df["Segment"],
                marker={"color": [CMAP[s] for s in spend_df["Segment"]], "cornerradius": 6},
                text=text_vals,
                textposition="outside",
                textfont={"family": FONT_STACK, "size": 11.5, "color": "#334155"},
                cliponaxis=False,
                hovertemplate="<b>%{customdata}</b><br>" + spend_mode + " spending: $%{x:,.0f}<extra></extra>",
            )
        )
        max_sp = float(spend_df["Total_Spending"].max()) if not spend_df.empty else 1.0
        style_plotly(
            bar_sp,
            height=500,
            show_legend=False,
            margin={"l": 10, "r": 62, "t": 12, "b": 28},
            x_grid=True,
            y_grid=False,
        )
        bar_sp.update_xaxes(range=[0, max_sp * 1.24], tickprefix="$", tickformat="~s")
        render_chart(bar_sp, alt=f"Horizontal bar chart comparing {spend_mode.lower()} spending across customer segments")


@st.fragment
def demographics_card(view) -> None:
    with st.container(border=True, key="card_demo", height="stretch"):
        demo_dim = card_header_with_toggle(
            "Customer demographics",
            "Education and household composition across segments",
            ["Education", "Living_With"],
            key="ov_demo_dim",
            format_func=lambda x: "Living with" if x == "Living_With" else x,
        )
        active_order = [s for s in ORDER if s in view["Segment"].unique()]
        demo_ct = pd.crosstab(view["Segment"], view[demo_dim]).reindex(active_order, fill_value=0)
        y_wrapped = [wrap_seg_label(s) for s in demo_ct.index]
        demo_colors = ["#6366F1", "#0EA5E9", "#D97706"]
        fig_demo = go.Figure()
        for idx, col_name in enumerate(demo_ct.columns):
            fig_demo.add_trace(
                go.Bar(
                    x=demo_ct[col_name].tolist(),
                    y=y_wrapped,
                    orientation="h",
                    name=str(col_name),
                    customdata=list(demo_ct.index),
                    marker={"color": demo_colors[idx % len(demo_colors)]},
                    hovertemplate=f"<b>%{{customdata}}</b><br>{col_name}: %{{x:,}} customers<extra></extra>",
                )
            )
        fig_demo.update_layout(barmode="stack")
        style_plotly(
            fig_demo,
            height=375,
            show_legend=True,
            margin={"l": 10, "r": 16, "t": 12, "b": 30},
            x_grid=True,
            y_grid=False,
        )
        fig_demo.update_yaxes(autorange="reversed")
        render_chart(fig_demo, alt=f"Stacked horizontal bar chart showing {demo_dim} breakdown per segment")


@st.fragment
def comparison_card(view) -> None:
    with st.container(border=True, key="card_compare", height="stretch"):
        comp_mode = card_header_with_toggle(
            "Cluster comparison",
            "Compare shopping channel usage or campaign response",
            ["Channels", "Response"],
            key="ov_comp_mode",
        )
        if comp_mode == "Channels":
            ch_df = view.groupby("Segment")[list(CHANNELS)].mean().rename(columns=CHANNELS).round(2)
            fig_ch = go.Figure()
            for seg in ORDER:
                if seg not in ch_df.index:
                    continue
                fig_ch.add_trace(
                    go.Bar(
                        x=list(ch_df.columns),
                        y=ch_df.loc[seg].tolist(),
                        name=seg,
                        marker={"color": CMAP[seg], "cornerradius": 4},
                        hovertemplate=f"<b>{seg}</b><br>%{{x}}: %{{y:.2f}} avg orders<extra></extra>",
                    )
                )
            fig_ch.update_layout(barmode="group")
            style_plotly(
                fig_ch,
                height=375,
                show_legend=True,
                margin={"l": 12, "r": 14, "t": 12, "b": 30},
                x_grid=False,
                y_grid=True,
            )
            fig_ch.update_yaxes(title_text="Avg orders")
            render_chart(fig_ch, alt="Grouped bar chart comparing average web, catalog, store, and deal purchases across segments")
        else:
            resp_df = (
                view.groupby("Segment", as_index=False)["Response"]
                .mean()
                .sort_values("Response", ascending=True)
            )
            resp_df["Label"] = resp_df["Segment"].map(wrap_seg_label)
            fig_resp = go.Figure(
                go.Bar(
                    x=resp_df["Response"],
                    y=resp_df["Label"],
                    orientation="h",
                    customdata=resp_df["Segment"],
                    marker={"color": [CMAP[s] for s in resp_df["Segment"]], "cornerradius": 6},
                    text=[f"{r:.1%}" for r in resp_df["Response"]],
                    textposition="outside",
                    textfont={"family": FONT_STACK, "size": 11.5, "color": "#334155"},
                    cliponaxis=False,
                    hovertemplate="<b>%{customdata}</b><br>Response rate: %{x:.1%}<extra></extra>",
                )
            )
            max_r = float(resp_df["Response"].max()) if not resp_df.empty else 0.4
            style_plotly(
                fig_resp,
                height=375,
                show_legend=False,
                margin={"l": 10, "r": 56, "t": 12, "b": 28},
                x_grid=True,
                y_grid=False,
            )
            fig_resp.update_xaxes(range=[0, max(max_r * 1.25, 0.1)], tickformat=".0%")
            render_chart(fig_resp, alt="Horizontal bar chart comparing campaign acceptance rates across segments")


@st.fragment
def pca_card(view) -> None:
    with st.container(border=True, key="card_pca"):
        card_header_simple(
            "3D PCA cluster visualization",
            f"Customers projected into the 3 principal components used for clustering ({PCA_VAR_PCT:.2f}% variance explained)",
        )
        if not st.toggle("Show interactive 3D view", key="ov_show_3d", help="Off by default to keep scrolling smooth."):
            return
        st.iframe(pca_scene_html(view), height=660)


@st.fragment
def matrix_card(means) -> None:
    with st.container(border=True, key="card_matrix", height="stretch"):
        card_header_simple("Feature profile & demographics", "Inspect mean Z-score heatmap or demographic composition")
        view_mode = st.segmented_control(
            "View",
            ["Heatmap", "Education", "Living with"],
            default="Heatmap",
            required=True,
            key="seg_matrix_mode",
            label_visibility="collapsed",
        )
        if view_mode == "Heatmap":
            table = means.T
            z = table.sub(table.mean(axis=1), axis=0).div(table.std(axis=1), axis=0)
            y_cats = [FEAT_LABELS[f].replace(" ($)", "") for f in table.index]
            x_cats = [f"Cluster {i}" for i in CLUSTER_IDS]
            disp_text = [
                [
                    f"{float(table.loc[feat, seg]):.0%}" if feat == "Response" else f"{float(table.loc[feat, seg]):,.1f}"
                    for seg in ORDER
                ]
                for feat in table.index
            ]
            fig_hm = go.Figure(
                go.Heatmap(
                    z=z.values,
                    x=x_cats,
                    y=y_cats,
                    text=disp_text,
                    texttemplate="%{text}",
                    textfont={"family": FONT_STACK, "size": 11},
                    colorscale=[[0.0, "#DBEAFE"], [0.5, "#F8FAFC"], [1.0, "#6366F1"]],
                    zmin=-1.6,
                    zmax=1.6,
                    showscale=False,
                    hovertemplate="<b>%{y}</b> (%{x})<br>Mean: %{text}<br>Z-score: %{z:.2f}<extra></extra>",
                )
            )
            style_plotly(
                fig_hm,
                height=450,
                show_legend=False,
                margin={"l": 10, "r": 14, "t": 12, "b": 28},
                x_grid=False,
                y_grid=False,
            )
            fig_hm.update_yaxes(autorange="reversed")
            render_chart(fig_hm, alt="Heatmap of exact cluster feature means shaded by relative Z-score")
        else:
            col_dim = "Education" if view_mode == "Education" else "Living_With"
            pct_ct = (pd.crosstab(df["Segment"], df[col_dim], normalize="index") * 100).round(1).reindex(ORDER)
            y_wrapped = [wrap_seg_label(s) for s in pct_ct.index]
            demo_colors = ["#6366F1", "#0EA5E9", "#D97706"]
            fig_pct = go.Figure()
            for idx, c_name in enumerate(pct_ct.columns):
                fig_pct.add_trace(
                    go.Bar(
                        x=pct_ct[c_name].tolist(),
                        y=y_wrapped,
                        orientation="h",
                        name=str(c_name),
                        customdata=list(pct_ct.index),
                        marker={"color": demo_colors[idx % len(demo_colors)]},
                        hovertemplate=f"<b>%{{customdata}}</b><br>{c_name}: %{{x:.1f}}%<extra></extra>",
                    )
                )
            fig_pct.update_layout(barmode="stack")
            style_plotly(
                fig_pct,
                height=450,
                show_legend=True,
                margin={"l": 10, "r": 16, "t": 12, "b": 30},
                x_grid=True,
                y_grid=False,
            )
            fig_pct.update_xaxes(range=[0, 100], ticksuffix="%")
            fig_pct.update_yaxes(autorange="reversed")
            render_chart(fig_pct, alt=f"100% stacked bar chart showing {view_mode} distribution across the five segments")


@st.fragment
def boxplot_card() -> None:
    with st.container(border=True, key="card_box"):
        card_header_simple("Feature distribution across segments", "Compare spread, median, and quartiles for any feature")
        feat = st.selectbox(
            "Select feature to compare",
            PROFILE_FEATS,
            format_func=lambda f: FEAT_LABELS.get(f, f),
            key="seg_box_feat",
        )
        fig_box = go.Figure()
        for idx, seg in enumerate(ORDER):
            fig_box.add_trace(
                go.Box(
                    y=df.loc[df["Segment"] == seg, feat],
                    name=wrap_seg_label(seg),
                    marker_color=SEGMENT_PALETTE[idx],
                    boxmean=True,
                )
            )
        style_plotly(
            fig_box,
            height=400,
            show_legend=False,
            margin={"l": 14, "r": 16, "t": 14, "b": 48},
            x_grid=False,
            y_grid=True,
        )
        fig_box.update_yaxes(title_text=FEAT_LABELS.get(feat, feat))
        render_chart(fig_box, alt=f"Boxplot comparing {FEAT_LABELS.get(feat, feat)} across all five customer segments")


@st.fragment
def table_card(out: pd.DataFrame) -> None:
    with st.container(border=True, key="card_table"):
        c_q, c_cap, c_dl = st.columns([2.2, 1.0, 1.0], vertical_alignment="center")
        with c_q:
            query = st.text_input(
                "Search table",
                placeholder="Search by segment, education, or living arrangement...",
                label_visibility="collapsed",
                key="exp_search",
            )
        with c_cap:
            row_cap = st.selectbox(
                "Rows to display",
                ["All rows", "Top 50", "Top 200"],
                label_visibility="collapsed",
                key="exp_limit",
            )
        with c_dl:
            st.download_button(
                "Download CSV",
                out.to_csv(index=False),
                file_name="segments.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary",
                width="stretch",
            )

        shown = out
        if query.strip():
            q = query.strip().lower()
            mask = (
                shown["Segment"].str.lower().str.contains(q, na=False)
                | shown["Education"].str.lower().str.contains(q, na=False)
                | shown["Living_With"].str.lower().str.contains(q, na=False)
            )
            shown = shown[mask]

        if row_cap == "Top 50":
            shown = shown.head(50)
        elif row_cap == "Top 200":
            shown = shown.head(200)

        st.caption(f"Showing **{len(shown):,}** rows.")
        st.dataframe(
            shown,
            hide_index=True,
            height=540,
            column_config={
                "Income": st.column_config.NumberColumn("Income", format="$%,.0f"),
                "Total_Spending": st.column_config.NumberColumn("Total spending", format="$%,.0f"),
                "Response": st.column_config.CheckboxColumn("Response"),
                "Complain": st.column_config.CheckboxColumn("Complain"),
                "Cluster": st.column_config.NumberColumn("Cluster", format="%d"),
            },
            alt="Segmented customer dataset preview table",
        )


def distribution_chart(view: pd.DataFrame) -> None:
    """Ring chart plus a ranked list, so long segment names are never cut off."""
    counts = view["Segment"].value_counts()
    total = len(view)
    names = list(counts.index)
    donut = go.Figure(
        go.Pie(
            labels=names,
            values=counts.tolist(),
            hole=0.72,
            sort=False,
            direction="clockwise",
            pull=[0.06] + [0] * (len(names) - 1),
            textinfo="none",
            marker={"colors": [CMAP[s] for s in names], "line": {"color": "#FFFFFF", "width": 4}},
            hovertemplate="<b>%{label}</b><br>%{value:,} customers (%{percent})<extra></extra>",
        )
    )
    donut.add_annotation(
        text=f"<span style='font-size:30px;color:#0F172A'><b>{total:,}</b></span><br>"
        "<span style='font-size:12px;color:#64748B'>customers</span>",
        showarrow=False,
    )
    style_plotly(donut, height=270, show_legend=False, margin={"l": 8, "r": 8, "t": 12, "b": 8})
    render_chart(donut, alt="Ring chart of customer share across segments")

    top = int(counts.max())
    rows = "".join(
        f"""<div class="ciq-share">
            <span class="ciq-dot" style="background:{CMAP[name]};"></span>
            <span class="ciq-share-name">{escape(name)}</span>
            <span class="ciq-share-num">{n:,}</span>
            <span class="ciq-share-pct" style="color:{CMAP[name]};">{n / total:.1%}</span>
            <span class="ciq-share-track"><i style="width:{n / top:.1%};background:{CMAP[name]};"></i></span>
        </div>"""
        for name, n in counts.items()
    )
    st.html(rows)


def overview_page() -> None:
    banner_slot = st.empty()
    view = render_inline_filters("ov")
    banner_slot.html(
        f"""<div class="ciq-page-banner">
            <div>
                <h1 class="ciq-page-title">Customer analytics overview</h1>
                <p class="ciq-page-sub">Monitor customer volume, spending power, income tiers, and campaign response across segments.</p>
            </div>
            <span class="ciq-pill">{len(view):,} active customers · Ward k=5</span>
        </div>"""
    )
    check_non_empty(view)

    # Five rounded KPI cards with colored icon containers
    render_kpi_grid(
        kpi_card_html(
            "Total Customers",
            f"{len(view):,}",
            f"{len(view) / len(df):.1%} of cleaned base",
            "users",
            "#6366F1",
            "#EEF2FF",
        ),
        kpi_card_html(
            "Total Segments",
            f"{int(view['Cluster'].nunique())}",
            "Ward Agglomerative clusters",
            "layers",
            "#0EA5E9",
            "#E0F2FE",
        ),
        kpi_card_html(
            "Average Income",
            f"${view['Income'].mean():,.0f}",
            f"Median ${view['Income'].median():,.0f}",
            "wallet",
            "#10B981",
            "#D1FAE5",
        ),
        kpi_card_html(
            "Average Spending",
            f"${view['Total_Spending'].mean():,.0f}",
            f"Median ${view['Total_Spending'].median():,.0f}",
            "bag",
            "#D97706",
            "#FEF3C7",
        ),
        kpi_card_html(
            "Response Rate",
            f"{view['Response'].mean():.1%}",
            f"{int(view['Response'].sum()):,} campaign acceptors",
            "spark",
            "#EC4899",
            "#FCE7F3",
        ),
    )

    # Row 1: Customer Segment Distribution (Donut) & Spending Analysis
    col_a, col_b = st.columns([1, 1.25], gap="medium")
    with col_a:
        with st.container(border=True, key="card_donut", height="stretch"):
            card_header_simple("Customer segment distribution", "Share of active customers in each segment")
            distribution_chart(view)

    with col_b:
        spending_card(view)

    # Row 2: Income Analysis & Income vs Spending Scatter
    col_c, col_d = st.columns([1, 1.25], gap="medium")
    with col_c:
        with st.container(border=True, key="card_income", height="stretch"):
            card_header_simple("Income analysis", "Customer distribution across annual income brackets")
            bins = [0, 25000, 45000, 65000, 85000, 200000]
            bin_labels = ["<$25k", "$25k–$45k", "$45k–$65k", "$65k–$85k", "$85k+"]
            inc_binned = pd.cut(view["Income"], bins=bins, labels=bin_labels, include_lowest=True)
            inc_counts = (
                pd.DataFrame({"Bracket": inc_binned, "Segment": view["Segment"]})
                .groupby(["Bracket", "Segment"], observed=False)
                .size()
                .unstack(fill_value=0)
            )
            active_segs = [s for s in ORDER if s in inc_counts.columns]
            fig_inc = go.Figure()
            for seg in active_segs:
                fig_inc.add_trace(
                    go.Bar(
                        x=[str(b) for b in inc_counts.index],
                        y=inc_counts[seg].tolist(),
                        name=seg,
                        marker={"color": CMAP[seg]},
                        hovertemplate=f"<b>{seg}</b><br>Bracket: %{{x}}<br>Customers: %{{y:,}}<extra></extra>",
                    )
                )
            fig_inc.update_layout(barmode="stack")
            style_plotly(
                fig_inc,
                height=385,
                show_legend=True,
                margin={"l": 12, "r": 14, "t": 10, "b": 30},
                x_grid=False,
                y_grid=True,
            )
            fig_inc.update_yaxes(title_text="Customers")
            render_chart(fig_inc, alt="Stacked bar chart showing customer counts across annual income brackets by segment")

    with col_d:
        with st.container(border=True, key="card_scatter", height="stretch"):
            card_header_simple("Income vs. spending", "Relationship between annual household income and total spend")
            fig_sc = go.Figure()
            for seg in ORDER:
                sub = view[view["Segment"] == seg]
                if sub.empty:
                    continue
                fig_sc.add_trace(
                    go.Scattergl(
                        x=sub["Total_Spending"],
                        y=sub["Income"],
                        mode="markers",
                        name=seg,
                        marker={
                            "color": CMAP[seg],
                            "size": 7,
                            "opacity": 0.72,
                            "line": {"width": 0.6, "color": "#FFFFFF"},
                        },
                        hovertemplate=f"<b>{seg}</b><br>Spending: $%{{x:,.0f}}<br>Income: $%{{y:,.0f}}<extra></extra>",
                    )
                )
            style_plotly(
                fig_sc,
                height=385,
                show_legend=True,
                margin={"l": 12, "r": 14, "t": 10, "b": 30},
                x_grid=True,
                y_grid=True,
            )
            fig_sc.update_xaxes(title_text="Total spending ($)", tickprefix="$", tickformat=",.0f")
            fig_sc.update_yaxes(title_text="Annual income ($)", tickprefix="$", tickformat="~s")
            render_chart(fig_sc, alt="Scatter plot of annual income against total spending colored by customer segment")

    # Row 3: Customer Demographics & Cluster Comparison
    col_e, col_f = st.columns(2, gap="medium")
    with col_e:
        demographics_card(view)

    with col_f:
        comparison_card(view)

    pca_card(view)


def segments_page() -> None:
    render_page_banner(
        "Customer segments",
        "Explore cluster sizes, income and spending profiles, demographics, and recommended actions.",
        f"{len(CLUSTER_IDS)} discovered segments",
    )

    # Five distinct harmonious light-theme segment cards
    seg_grid = st.grid(len(CLUSTER_IDS), min_column_width=210, gap="medium")
    with seg_grid:
        for cid in CLUSTER_IDS:
            sub = df[df["Cluster"] == cid]
            count = len(sub)
            share = count / len(df)
            color = SEGMENT_PALETTE[cid % len(SEGMENT_PALETTE)]
            soft = SEGMENT_SOFT_BG[cid % len(SEGMENT_SOFT_BG)]
            top_edu = sub["Education"].mode().iloc[0]
            top_live = sub["Living_With"].mode().iloc[0]
            st.html(
                f"""<div class="ciq-seg-card" style="border-top: 4px solid {color};">
                    <span class="ciq-seg-tag" style="background:{soft};color:{color};">Cluster {cid} · {share:.1%}</span>
                    <div class="ciq-seg-name">{escape(NAMES[cid])}</div>
                    <div class="ciq-seg-stat-row">
                        <div>
                            <div class="ciq-seg-stat-lbl">Customers</div>
                            <div class="ciq-seg-stat-val">{count:,}</div>
                        </div>
                        <div>
                            <div class="ciq-seg-stat-lbl">Response</div>
                            <div class="ciq-seg-stat-val">{sub['Response'].mean():.1%}</div>
                        </div>
                        <div>
                            <div class="ciq-seg-stat-lbl">Avg income</div>
                            <div class="ciq-seg-stat-val">${sub['Income'].mean():,.0f}</div>
                        </div>
                        <div>
                            <div class="ciq-seg-stat-lbl">Avg spend</div>
                            <div class="ciq-seg-stat-val">${sub['Total_Spending'].mean():,.0f}</div>
                        </div>
                    </div>
                    <div class="ciq-kpi-sub">
                        <strong>Profile:</strong> {escape(top_edu)} · {escape(top_live)} · {sub['Total_Children'].mean():.2f} children · {sub['NumWebVisitsMonth'].mean():.1f} web visits/mo
                    </div>
                    <div class="ciq-kpi-sub" style="margin-top:auto;">
                        <strong>Strategy:</strong> {escape(ACTIONS[cid])}
                    </div>
                </div>"""
            )

    means = df.groupby("Segment")[PROFILE_FEATS].mean().loc[ORDER]

    # Row 1: Segment Distribution & Income/Spending Comparison
    col_a, col_b = st.columns([1, 1.3], gap="medium")
    with col_a:
        with st.container(border=True, key="card_seg_count", height="stretch"):
            card_header_simple("Segment distribution", "Customer count and share across all 5 clusters")
            cnt_df = df["Segment"].value_counts().reindex(ORDER).reset_index()
            cnt_df.columns = ["Segment", "Customers"]
            cnt_df["Label"] = cnt_df["Segment"].map(wrap_seg_label)
            fig_cnt = go.Figure(
                go.Bar(
                    x=cnt_df["Customers"],
                    y=cnt_df["Label"],
                    orientation="h",
                    customdata=cnt_df["Segment"],
                    marker={"color": [CMAP[s] for s in cnt_df["Segment"]], "cornerradius": 6},
                    text=[f"{n:,} ({n / len(df):.1%})" for n in cnt_df["Customers"]],
                    textposition="outside",
                    textfont={"family": FONT_STACK, "size": 11.5, "color": "#334155"},
                    cliponaxis=False,
                    hovertemplate="<b>%{customdata}</b><br>Customers: %{x:,}<extra></extra>",
                )
            )
            style_plotly(
                fig_cnt,
                height=395,
                show_legend=False,
                margin={"l": 10, "r": 78, "t": 12, "b": 24},
                x_grid=True,
                y_grid=False,
            )
            fig_cnt.update_xaxes(range=[0, float(cnt_df["Customers"].max()) * 1.34])
            fig_cnt.update_yaxes(autorange="reversed")
            render_chart(fig_cnt, alt="Horizontal bar chart showing exact customer counts across all five segments")

    with col_b:
        with st.container(border=True, key="card_seg_money", height="stretch"):
            card_header_simple("Income & spending comparison", "Average annual income vs. average total spending per segment")
            inc_sp = (
                df.groupby("Segment", as_index=False)[["Income", "Total_Spending"]]
                .mean()
                .round(0)
                .set_index("Segment")
                .reindex(ORDER)
                .reset_index()
            )
            x_wrapped = [wrap_seg_label(s) for s in inc_sp["Segment"]]
            fig_is = go.Figure()
            fig_is.add_trace(
                go.Bar(
                    x=x_wrapped,
                    y=inc_sp["Income"],
                    name="Average Income",
                    customdata=inc_sp["Segment"],
                    marker={"color": "#6366F1", "cornerradius": 5},
                    yaxis="y",
                    offsetgroup=0,
                    hovertemplate="<b>%{customdata}</b><br>Avg Income: $%{y:,.0f}<extra></extra>",
                )
            )
            fig_is.add_trace(
                go.Bar(
                    x=x_wrapped,
                    y=inc_sp["Total_Spending"],
                    name="Average Spending",
                    customdata=inc_sp["Segment"],
                    marker={"color": "#10B981", "cornerradius": 5},
                    yaxis="y2",
                    offsetgroup=1,
                    hovertemplate="<b>%{customdata}</b><br>Avg Spending: $%{y:,.0f}<extra></extra>",
                )
            )
            style_plotly(
                fig_is,
                height=395,
                show_legend=True,
                margin={"l": 14, "r": 22, "t": 18, "b": 30},
                x_grid=False,
                y_grid=True,
            )
            fig_is.update_layout(
                barmode="group",
                yaxis={
                    "title": {"text": "Avg income ($)", "standoff": 8},
                    "tickprefix": "$",
                    "tickformat": "~s",
                    "gridcolor": "#E2E8F0",
                    "automargin": True,
                },
                yaxis2={
                    "title": {"text": "Avg spending ($)", "standoff": 10},
                    "tickprefix": "$",
                    "tickformat": ",.0f",
                    "nticks": 6,
                    "overlaying": "y",
                    "side": "right",
                    "showgrid": False,
                    "automargin": True,
                    "tickfont": {"family": FONT_STACK, "size": 12, "color": "#475569"},
                    "title_font": {"family": FONT_STACK, "size": 12, "color": "#475569"},
                },
            )
            render_chart(fig_is, alt="Dual-axis grouped bar chart comparing average income and average spending across the five clusters")

    # Row 2: Radar Comparison & Feature Heatmap / Demographics
    col_c, col_d = st.columns([1, 1.25], gap="medium")
    with col_c:
        with st.container(border=True, key="card_radar", height="stretch"):
            card_header_simple("Segment profile radar", "Normalized mean score (1.0 = highest across all segments)")
            axes = ["Income", "Total_Spending", "NumWebPurchases", "NumStorePurchases", "Total_Children", "Response"]
            axis_labels = ["Income", "Spending", "Web", "Store", "Children", "Response"]
            scaled = (means[axes] / means[axes].max()).round(2)
            fig_rad = go.Figure()
            for idx, seg in enumerate(ORDER):
                vals = scaled.loc[seg].tolist()
                fig_rad.add_trace(
                    go.Scatterpolar(
                        r=vals + vals[:1],
                        theta=axis_labels + axis_labels[:1],
                        name=seg,
                        line={"color": SEGMENT_PALETTE[idx], "width": 2.2},
                        fill="toself",
                        opacity=0.85,
                        hovertemplate=f"<b>{seg}</b><br>%{{theta}}: %{{r:.2f}}<extra></extra>",
                    )
                )
            style_plotly(
                fig_rad,
                height=450,
                show_legend=True,
                margin={"l": 36, "r": 36, "t": 22, "b": 30},
            )
            fig_rad.update_layout(
                polar={
                    "bgcolor": "#FFFFFF",
                    "radialaxis": {"visible": True, "range": [0, 1.05], "gridcolor": "#E2E8F0", "tickfont": {"size": 10, "color": "#64748B"}},
                    "angularaxis": {"gridcolor": "#E2E8F0", "tickfont": {"size": 11.5, "color": "#334155"}},
                },
            )
            render_chart(fig_rad, alt="Radar chart comparing normalized segment profiles across income, spending, web, store, children, and response")

    with col_d:
        matrix_card(means)

    # Row 3: Interactive Feature Distribution Boxplot
    boxplot_card()


IST = timezone(timedelta(hours=5, minutes=30))

FIELD_LABELS = {
    "Education": "Education",
    "Living_With": "Living with",
    "Age": "Age",
    "Total_Children": "Children",
    "Income": "Income",
    "Customer_Tenure_Days": "Tenure",
    "Total_Spending": "Total spending",
    "Recency": "Days since purchase",
    "NumWebPurchases": "Web purchases",
    "NumCatalogPurchases": "Catalog purchases",
    "NumStorePurchases": "Store purchases",
    "NumDealsPurchases": "Deal purchases",
    "NumWebVisitsMonth": "Web visits / month",
    "Response": "Accepted campaign",
    "Complain": "Has complained",
}


def fmt_field(name: str, value) -> str:
    if name in ("Income", "Total_Spending"):
        return f"${value:,.0f}"
    if name in ("Response", "Complain"):
        return "Yes" if value else "No"
    return str(value)


def score_profile(row: dict) -> None:
    """Run the model and remember the result, plus what changed since last time."""
    encoded = pd.get_dummies(pd.DataFrame([row]), columns=CATS, dtype=float)
    aligned = encoded.reindex(columns=model_cols, fill_value=0.0)
    point = pca.transform(scaler.transform(aligned))
    proba = knn.predict_proba(point)[0]
    previous = st.session_state.get("prediction")
    st.session_state["prediction"] = {
        "number": previous["number"] + 1 if previous else 1,
        "time": datetime.now(IST).strftime("%I:%M:%S %p IST"),
        "row": row,
        "point": point[0],
        "proba": proba,
        "pred": int(knn.classes_[proba.argmax()]),
        "previous_pred": previous["pred"] if previous else None,
        "changes": [
            f"{FIELD_LABELS[k]}: {fmt_field(k, previous['row'][k])} → {fmt_field(k, v)}"
            for k, v in row.items()
            if previous and previous["row"][k] != v
        ],
    }


def predict_page() -> None:
    render_page_banner(
        "Predict customer segment",
        "Fill in the customer details, then press Predict. The result appears below the form.",
        "Live ML inference",
    )

    with st.form("predict_form"):
        card_header_simple("1. Demographics & tenure", "Who the customer is")
        a, b, c = st.columns(3)
        edu = a.selectbox("Education", EDUS, key="p_edu", help="Consolidated education tier from training preprocessing.")
        live = b.selectbox("Living with", LIVES, key="p_live", help="Partner (Married/Together) or Alone.")
        income = c.number_input("Annual income ($)", min_value=0, max_value=599999, step=1000, key="p_income")
        age = a.slider("Age (years)", 18, 89, key="p_age")
        children = b.slider("Children at home", 0, 3, key="p_children", help="Combined Kidhome + Teenhome.")
        tenure = c.slider("Customer tenure (days)", 0, 700, key="p_tenure", help="Days enrolled relative to dataset max date.")

        card_header_simple("2. Spending & recency", "How much and how recently")
        a, b = st.columns(2)
        spending = a.number_input("Total spending ($)", min_value=0, max_value=3000, step=50, key="p_spending")
        recency = b.slider("Days since last purchase", 0, 99, key="p_recency")

        card_header_simple("3. Shopping channels & engagement", "Where the customer buys")
        a, b, c = st.columns(3)
        web_p = a.slider("Web purchases", 0, 30, key="p_web")
        cat_p = b.slider("Catalog purchases", 0, 30, key="p_catalog")
        store_p = c.slider("Store purchases", 0, 15, key="p_store")
        deals_p = a.slider("Deal purchases", 0, 15, key="p_deals")
        web_v = b.slider("Web visits per month", 0, 20, key="p_visits")
        resp = int(c.toggle("Accepted last campaign", key="p_resp"))
        comp = int(c.toggle("Has complained", key="p_comp"))

        submitted = st.form_submit_button(
            "Predict customer segment",
            type="primary",
            icon=":material/person_search:",
            width="stretch",
        )

    if submitted:
        score_profile(
            {
                "Education": edu,
                "Living_With": live,
                "Age": age,
                "Total_Children": children,
                "Income": income,
                "Customer_Tenure_Days": tenure,
                "Total_Spending": spending,
                "Recency": recency,
                "NumWebPurchases": web_p,
                "NumCatalogPurchases": cat_p,
                "NumStorePurchases": store_p,
                "NumDealsPurchases": deals_p,
                "NumWebVisitsMonth": web_v,
                "Response": resp,
                "Complain": comp,
            }
        )

    result = st.session_state.get("prediction")
    if result is None:
        render_reference()
    else:
        render_result(result, is_new=submitted)


def render_reference() -> None:
    with st.container(border=True, key="card_pred_ref"):
        card_header_simple("Pipeline & segment reference", "Inputs pass through the exact notebook preprocessing flow")
        st.info(
            "Complete the form and click **Predict customer segment**. The profile is one-hot encoded, standardized, projected into 3D PCA space, and matched via 15 nearest neighbors to the five Agglomerative clusters.",
            title="Ready to score",
            icon=":material/info:",
        )
        ref_df = (
            df.groupby("Cluster")
            .agg(
                Segment=("Segment", "first"),
                Customers=("Cluster", "size"),
                Avg_Income=("Income", "mean"),
                Avg_Spend=("Total_Spending", "mean"),
            )
            .reset_index()
        )
        st.dataframe(
            ref_df,
            hide_index=True,
            column_config={
                "Cluster": st.column_config.NumberColumn("ID", format="%d"),
                "Customers": st.column_config.NumberColumn("Count", format="%d"),
                "Avg_Income": st.column_config.NumberColumn("Avg income", format="$%,.0f"),
                "Avg_Spend": st.column_config.NumberColumn("Avg spend", format="$%,.0f"),
            },
            alt="Reference summary of the five customer segments",
        )


def render_result(result: dict, *, is_new: bool) -> None:
    row, point, proba, pred = result["row"], result["point"], result["proba"], result["pred"]
    number = result["number"]
    age, children, income = row["Age"], row["Total_Children"], row["Income"]
    spending, recency, web_v = row["Total_Spending"], row["Recency"], row["NumWebVisitsMonth"]
    web_p, cat_p, store_p = row["NumWebPurchases"], row["NumCatalogPurchases"], row["NumStorePurchases"]

    total_orders = web_p + cat_p + store_p
    if spending > 0 and total_orders == 0:
        st.warning(
            "Total spending is positive while web, catalog, and store purchase counts are all 0.",
            title="Input validation note",
            icon=":material/warning:",
        )
    if income == 0 and spending > 500:
        st.warning(
            "Income is $0 alongside high spending; extreme combinations can shift PCA coordinates.",
            title="Input validation note",
            icon=":material/warning:",
        )

    accent = SEGMENT_PALETTE[pred % len(SEGMENT_PALETTE)]
    soft = SEGMENT_SOFT_BG[pred % len(SEGMENT_SOFT_BG)]
    cluster_sub = df[df["Cluster"] == pred]

    previous = result["previous_pred"]
    if previous is None:
        status = "First prediction"
    elif previous != pred:
        status = f"Segment changed: {NAMES[previous]} → {NAMES[pred]}"
    else:
        status = "Segment is the same as the previous prediction"
    if previous is None:
        changed = ""
    elif result["changes"]:
        changed = "You changed: " + "; ".join(result["changes"])
    else:
        changed = "Inputs are the same as last time"

    # A new key per prediction remounts the card, so the highlight animation replays
    with st.container(key=f"result_{number}"):
        st.html(
            f"""<style>
            @keyframes ciq-new-{number} {{ 0% {{ box-shadow: 0 0 0 8px {accent}66; }} 100% {{ box-shadow: 0 0 0 0 {accent}00; }} }}
            .ciq-result-{number} {{ animation: ciq-new-{number} 1.6s ease-out 2; scroll-margin-top: 6rem; }}
            </style>
            <div class="ciq-kpi-card ciq-result-{number}" style="--soft:{soft}; border: 2px solid {accent};">
                <div class="ciq-kpi-top">
                    <span class="ciq-seg-tag" style="background:{accent};color:#FFFFFF;">{"NEW · " if is_new else ""}Prediction #{number} · {result["time"]}</span>
                    <span class="ciq-kpi-sub">{proba.max():.0%} neighbor match (15-NN)</span>
                </div>
                <div class="ciq-kpi-value">Cluster {pred}: {escape(NAMES[pred])}</div>
                <div class="ciq-kpi-sub"><strong>{escape(status)}</strong></div>
                <div class="ciq-kpi-sub">{escape(changed)}</div>
                <div class="ciq-kpi-sub"><strong>Recommended action:</strong> {escape(ACTIONS[pred])}</div>
                <div class="ciq-kpi-sub">PCA coordinates: PC1 = {point[0]:.2f}, PC2 = {point[1]:.2f}, PC3 = {point[2]:.2f}</div>
            </div>"""
        )

    if is_new:
        st.toast(f"New prediction #{number}: {NAMES[pred]}", icon=":material/check_circle:")
        st.html(
            f"""<script>
            setTimeout(() => document.querySelector(".ciq-result-{number}")
                ?.scrollIntoView({{behavior: "smooth", block: "start"}}), 150);
            </script>""",
            unsafe_allow_javascript=True,
        )

    with st.container(border=True, key="card_pred_compare"):
        card_header_simple("Entered profile vs. cluster average", f"Comparison against Cluster {pred} ({len(cluster_sub):,} customers)")
        comp_df = pd.DataFrame(
            [
                {"Attribute": "Annual income", "Entered": f"${income:,.0f}", "Cluster mean": f"${cluster_sub['Income'].mean():,.0f}"},
                {"Attribute": "Total spending", "Entered": f"${spending:,.0f}", "Cluster mean": f"${cluster_sub['Total_Spending'].mean():,.0f}"},
                {"Attribute": "Age", "Entered": f"{age} yrs", "Cluster mean": f"{cluster_sub['Age'].mean():.1f} yrs"},
                {"Attribute": "Children at home", "Entered": f"{children}", "Cluster mean": f"{cluster_sub['Total_Children'].mean():.2f}"},
                {"Attribute": "Recency", "Entered": f"{recency} days", "Cluster mean": f"{cluster_sub['Recency'].mean():.1f} days"},
                {"Attribute": "Web visits / mo", "Entered": f"{web_v}", "Cluster mean": f"{cluster_sub['NumWebVisitsMonth'].mean():.1f}"},
            ]
        )
        st.dataframe(
            comp_df,
            hide_index=True,
            alt="Comparison between entered customer details and predicted cluster averages",
        )

    with st.container(border=True, key="card_pred_votes"):
        card_header_simple("15-NN neighbor vote share", "Proximity across all five segments in 3D PCA space")
        match_df = pd.DataFrame(
            {
                "Segment": [NAMES[int(c)] for c in knn.classes_],
                "Share": proba,
            }
        ).sort_values("Share", ascending=True)
        match_df["Label"] = match_df["Segment"].map(wrap_seg_label)
        fig_m = go.Figure(
            go.Bar(
                x=match_df["Share"],
                y=match_df["Label"],
                orientation="h",
                customdata=match_df["Segment"],
                marker={"color": [CMAP[s] for s in match_df["Segment"]], "cornerradius": 6},
                text=[f"{v:.0%}" for v in match_df["Share"]],
                textposition="outside",
                textfont={"family": FONT_STACK, "size": 11.5, "color": "#334155"},
                cliponaxis=False,
                hovertemplate="<b>%{customdata}</b><br>Neighbor share: %{x:.0%}<extra></extra>",
            )
        )
        style_plotly(
            fig_m,
            height=260,
            show_legend=False,
            margin={"l": 10, "r": 46, "t": 10, "b": 22},
            x_grid=True,
            y_grid=False,
        )
        fig_m.update_xaxes(range=[0, 1.15], tickformat=".0%")
        render_chart(fig_m, alt=f"Horizontal bar chart of nearest-neighbor vote shares, highest for {NAMES[pred]}")

    with st.container(border=True, key="card_pred_pos"):
        card_header_simple("Market position", "Entered profile (red star) relative to all existing customers")
        fig_pos = go.Figure()
        for seg in ORDER:
            sub = df[df["Segment"] == seg]
            fig_pos.add_trace(
                go.Scattergl(
                    x=sub["Total_Spending"],
                    y=sub["Income"],
                    mode="markers",
                    name=seg,
                    marker={"color": CMAP[seg], "size": 6, "opacity": 0.25},
                    hovertemplate=f"<b>{seg}</b><br>Spending: $%{{x:,.0f}}<br>Income: $%{{y:,.0f}}<extra></extra>",
                )
            )
        fig_pos.add_trace(
            go.Scattergl(
                x=[spending],
                y=[income],
                mode="markers",
                name="This customer",
                marker={"symbol": "star", "size": 18, "color": "#EF4444", "line": {"width": 1.5, "color": "#FFFFFF"}},
                hovertemplate="<b>This customer</b><br>Spending: $%{x:,.0f}<br>Income: $%{y:,.0f}<extra></extra>",
            )
        )
        style_plotly(
            fig_pos,
            height=330,
            show_legend=True,
            margin={"l": 12, "r": 14, "t": 12, "b": 30},
            x_grid=True,
            y_grid=True,
        )
        fig_pos.update_xaxes(title_text="Spending ($)", tickprefix="$", tickformat=",.0f")
        fig_pos.update_yaxes(title_text="Income ($)", tickprefix="$", tickformat="~s")
        render_chart(fig_pos, alt="Scatter plot showing the predicted customer positioned against existing clusters")


def explorer_page() -> None:
    banner_slot = st.empty()
    view = render_inline_filters("exp")
    banner_slot.html(
        f"""<div class="ciq-page-banner">
            <div>
                <h1 class="ciq-page-title">Dataset explorer</h1>
                <p class="ciq-page-sub">Inspect the cleaned and segmented dataset, review column statistics, search rows, and export CSV.</p>
            </div>
            <span class="ciq-pill">{len(view):,} rows selected</span>
        </div>"""
    )
    check_non_empty(view)

    out = view.drop(columns=["PC1", "PC2", "PC3"])

    render_kpi_grid(
        kpi_card_html(
            "Filtered Rows",
            f"{len(out):,}",
            f"of {len(df):,} total records",
            "table",
            "#6366F1",
            "#EEF2FF",
        ),
        kpi_card_html(
            "Total Columns",
            f"{out.shape[1]}",
            "15 features + Cluster & Segment",
            "cols",
            "#0EA5E9",
            "#E0F2FE",
        ),
        kpi_card_html(
            "Missing Values",
            f"{int(out.isna().sum().sum())}",
            "Median income imputed",
            "check",
            "#10B981",
            "#D1FAE5",
        ),
        kpi_card_html(
            "Active Segments",
            f"{int(out['Cluster'].nunique())}",
            "Ward Agglomerative clusters",
            "layers",
            "#D97706",
            "#FEF3C7",
        ),
    )

    tab_preview, tab_schema = st.tabs(["Data preview & export", "Column information"])

    with tab_preview:
        table_card(out)

    with tab_schema:
        with st.container(border=True, key="card_schema"):
            card_header_simple("Column metadata & summary", "Computed directly from the active filtered cohort")
            schema_rows = []
            for col in out.columns:
                ser = out[col]
                is_num = pd.api.types.is_numeric_dtype(ser)
                schema_rows.append(
                    {
                        "Column": col,
                        "Type": str(ser.dtype),
                        "Non-Null": int(ser.notna().sum()),
                        "Unique": int(ser.nunique()),
                        "Min / Mode": f"{ser.min():,.2f}" if is_num else str(ser.mode().iloc[0]),
                        "Mean / Top Share": (
                            f"{ser.mean():,.2f}"
                            if is_num
                            else f"{(ser == ser.mode().iloc[0]).mean():.1%}"
                        ),
                        "Max": f"{ser.max():,.2f}" if is_num else "—",
                    }
                )
            st.dataframe(
                pd.DataFrame(schema_rows),
                hide_index=True,
                height=560,
                alt="Column dictionary and descriptive statistics table",
            )


PREDICT_DEFAULTS = {
    "p_edu": EDUS[0], "p_live": LIVES[0], "p_income": 50000, "p_age": 45, "p_children": 1,
    "p_tenure": 350, "p_spending": 500, "p_recency": 30, "p_web": 4, "p_catalog": 2,
    "p_store": 5, "p_deals": 2, "p_visits": 5, "p_resp": False, "p_comp": False,
}
for key, value in PREDICT_DEFAULTS.items():
    st.session_state[key] = st.session_state.get(key, value)
for key in ("f_segments", "f_education", "f_living"):
    if key in st.session_state:
        st.session_state[key] = st.session_state[key]

inject_light_glass_styles()
selected_page = render_top_navbar()

if selected_page == "Overview":
    overview_page()
elif selected_page == "Customer Segments":
    segments_page()
elif selected_page == "Predict":
    predict_page()
elif selected_page == "Dataset Explorer":
    explorer_page()

inject_content_protection()