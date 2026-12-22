"""CustomerIQ — Professional Customer Segmentation & Analytics Dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure dashboard/ is on sys.path whether run from repo root or dashboard/
DASHBOARD_DIR = Path(__file__).resolve().parent
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from src.components import render_footer, render_sidebar, render_top_header
from src.data import apply_period_and_search, load_bundle
from src.styles import inject_styles
from src.views.data_view import render_data_view
from src.views.overview import render_overview
from src.views.predict import render_predict
from src.views.segments import render_segments

st.set_page_config(
    page_title="CustomerIQ — Customer Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    if "theme" not in st.session_state:
        st.session_state["theme"] = "light"

    theme_mode = st.session_state["theme"]
    inject_styles(theme_mode)

    try:
        bundle = load_bundle()
    except FileNotFoundError as exc:
        st.error(f"Dataset missing: {exc}")
        st.stop()
    except Exception as exc:
        st.error(f"Failed to initialize CustomerIQ pipeline: {exc}")
        st.stop()

    mobile = "Mobi" in (st.context.headers.get("User-Agent") or "")

    # Fixed dark navy sidebar navigation
    page = render_sidebar(bundle)

    # Compute base filtered view using current header search/period state for live alert counts
    pre_search = st.session_state.get("global_search", "")
    pre_period = st.session_state.get("period_filter", bundle.period_options[0])
    prelim_df = apply_period_and_search(bundle.df, pre_period, pre_search, bundle.has_dates)

    # Top SaaS header bar (search, period selector, notifications, theme toggle)
    search_query, period = render_top_header(bundle, prelim_df)
    base_df = apply_period_and_search(bundle.df, period, search_query, bundle.has_dates)

    # Page routing
    if page == "Overview":
        render_overview(bundle, base_df, theme_mode=theme_mode, mobile=mobile)
    elif page == "Segments":
        render_segments(bundle, base_df, theme_mode=theme_mode, mobile=mobile)
    elif page == "Predict":
        render_predict(bundle, theme_mode=theme_mode, mobile=mobile)
    elif page == "Data":
        render_data_view(bundle, base_df, theme_mode=theme_mode)

    render_footer(bundle)


if __name__ == "__main__":
    main()
