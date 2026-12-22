"""Global SaaS styling system for CustomerIQ (Light & Dark themes + Dark Navy Sidebar)."""

import streamlit as st

from src.config import get_theme


def inject_styles(theme_mode: str = "light") -> None:
    """Inject responsive CSS tokens, dark navy sidebar theme, and SaaS component styles."""
    t = get_theme(theme_mode)
    is_dark = theme_mode == "dark"

    input_bg = "#162238" if is_dark else "#F8FAFC"
    input_focus_bg = "#1A2942" if is_dark else "#FFFFFF"
    tag_bg = "rgba(59, 130, 246, 0.22)" if is_dark else "#EFF6FF"
    tag_text = "#93C5FD" if is_dark else "#1D4ED8"
    popover_bg = "#111A2E" if is_dark else "#FFFFFF"
    header_btn_bg = "#162238" if is_dark else "#FFFFFF"
    header_btn_text = "#E2E8F0" if is_dark else "#334155"
    sidebar_collapse_color = "#94A3B8" if not is_dark else "#94A3B8"
    toggle_track_border = "#2B3E5E" if is_dark else "#E2E8F0"
    main_toggle_bg = "#1E293B" if is_dark else "#F1F5F9"
    scrollbar_thumb = "#334155" if is_dark else "#CBD5E1"
    tab_bg = "#162238" if is_dark else "#F1F5F9"
    table_border = "#22314D" if is_dark else "#E5EAF2"

    css = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {{
    --ciq-bg: {t['bg']};
    --ciq-surface: {t['surface']};
    --ciq-surface-alt: {t['surface_alt']};
    --ciq-border: {t['border']};
    --ciq-border-strong: {t['border_strong']};
    --ciq-text: {t['text']};
    --ciq-text-secondary: {t['text_secondary']};
    --ciq-text-muted: {t['text_muted']};
    --ciq-shadow: {t['shadow']};
    --ciq-shadow-hover: {t['shadow_hover']};
    --ciq-blue: #3B82F6;
    --ciq-purple: #8B5CF6;
    --ciq-green: #10B981;
    --ciq-orange: #F59E0B;
    --ciq-cyan: #06B6D4;
}}

/* Global typography & canvas */
html, body, .stApp, [data-testid="stAppViewContainer"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    background-color: var(--ciq-bg) !important;
    color: var(--ciq-text) !important;
}}

[data-testid="stMain"] {{
    background-color: var(--ciq-bg) !important;
}}

/* Make native header minimal & transparent so top SaaS bar sits cleanly */
header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 2.25rem !important;
}}
[data-testid="stToolbar"] {{
    right: 0.75rem !important;
    top: 0.25rem !important;
}}
[data-testid="stAppDeployButton"],
#MainMenu {{
    visibility: hidden !important;
    display: none !important;
}}

/* Sidebar reopen button visible on collapsed/mobile */
[data-testid="collapsedControl"] {{
    color: var(--ciq-text) !important;
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 10px !important;
    box-shadow: var(--ciq-shadow) !important;
}}

/* Main content container */
.block-container {{
    padding: 0.75rem 2rem 2.5rem !important;
    max-width: 1440px !important;
}}

/* Remove heading anchor pin icons */
[data-testid="stHeaderActionElements"],
.stHeadingWithActionElements a,
h1 a, h2 a, h3 a, h4 a,
.header-anchor {{
    display: none !important;
}}

/* Scrollbar polish */
::-webkit-scrollbar {{ width: 7px; height: 7px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: {scrollbar_thumb}; border-radius: 999px; }}

/* ================================================================
   FIXED DARK NAVY SIDEBAR
   ================================================================ */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {t['sidebar_bg_start']} 0%, {t['sidebar_bg_end']} 100%) !important;
    border-right: 1px solid {t['sidebar_border']} !important;
    min-width: 256px !important;
    max-width: 264px !important;
}}

section[data-testid="stSidebar"] > div:first-child {{
    padding: 1.25rem 1rem 1rem !important;
    display: flex !important;
    flex-direction: column !important;
    height: 100vh !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
    display: flex !important;
    flex-direction: column !important;
    height: 100% !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
    flex: 1 1 auto !important;
    display: flex !important;
    flex-direction: column !important;
    padding-top: 0.25rem !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {{
    color: {sidebar_collapse_color} !important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover {{
    color: #FFFFFF !important;
    background: rgba(255,255,255,0.08) !important;
}}

/* Sidebar branding */
.ciq-brand {{
    display: flex;
    align-items: center;
    gap: 0.78rem;
    padding: 0.2rem 0.35rem 1.15rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
}}
.ciq-brand-logo {{
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2563EB 0%, #4F46E5 55%, #06B6D4 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.42);
    flex-shrink: 0;
}}
.ciq-brand-text {{
    line-height: 1.15;
}}
.ciq-brand-title {{
    font-size: 1.18rem;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.025em;
}}
.ciq-brand-tagline {{
    font-size: 0.71rem;
    font-weight: 500;
    color: #94A3B8;
    letter-spacing: 0.03em;
    margin-top: 0.18rem;
}}

.ciq-nav-label {{
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #64748B;
    padding: 0.25rem 0.6rem 0.5rem;
}}

/* Sidebar navigation buttons */
section[data-testid="stSidebar"] .stButton > button {{
    width: 100% !important;
    justify-content: flex-start !important;
    padding: 0.68rem 0.9rem !important;
    border-radius: 11px !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    margin-bottom: 0.2rem !important;
    transition: background-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease !important;
    text-align: left !important;
}}
section[data-testid="stSidebar"] .stButton > button p {{
    font-size: 0.9rem !important;
    font-weight: inherit !important;
    margin: 0 !important;
}}

/* Inactive nav item */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #94A3B8 !important;
    box-shadow: none !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
    background: rgba(255, 255, 255, 0.07) !important;
    color: #F1F5F9 !important;
    border-color: rgba(148, 163, 184, 0.12) !important;
}}

/* Active nav item — Blue Gradient */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%) !important;
    border: 1px solid rgba(147, 197, 253, 0.25) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.38) !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
    background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 100%) !important;
}}

/* Sidebar spacer + info card */
.ciq-sidebar-meta {{
    margin-top: 1.4rem;
    padding: 0.85rem 0.9rem;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 12px;
}}
.ciq-sidebar-meta-title {{
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #64748B;
    margin-bottom: 0.5rem;
}}
.ciq-sidebar-stat {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.79rem;
    color: #CBD5E1;
    padding: 0.2rem 0;
}}
.ciq-sidebar-stat span:last-child {{
    font-weight: 600;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
}}

/* Sidebar bottom user profile */
.ciq-sidebar-spacer {{
    flex: 1 1 auto;
    min-height: 2rem;
}}
.ciq-user-card {{
    margin-top: auto;
    padding: 0.8rem 0.85rem;
    border-radius: 13px;
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.16);
    display: flex;
    align-items: center;
    gap: 0.72rem;
}}
.ciq-avatar {{
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%);
    color: #FFFFFF;
    font-size: 0.84rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    position: relative;
}}
.ciq-avatar-dot {{
    position: absolute;
    right: -2px;
    bottom: -2px;
    width: 11px;
    height: 11px;
    border-radius: 999px;
    background: #10B981;
    border: 2px solid #0B1221;
}}
.ciq-user-info {{
    min-width: 0;
    line-height: 1.25;
}}
.ciq-user-name {{
    font-size: 0.85rem;
    font-weight: 600;
    color: #F8FAFC;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.ciq-user-role {{
    font-size: 0.72rem;
    color: #94A3B8;
    display: flex;
    align-items: center;
    gap: 0.35rem;
    margin-top: 0.1rem;
}}
.ciq-online-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    color: #34D399;
    font-weight: 600;
}}
.ciq-online-dot {{
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: #10B981;
}}

/* ================================================================
   TOP SAAS HEADER BAR
   ================================================================ */
.st-key-ciq_topbar {{
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 15px !important;
    padding: 0.65rem 1rem !important;
    margin-bottom: 1.25rem !important;
    box-shadow: var(--ciq-shadow) !important;
}}
.st-key-ciq_topbar [data-testid="stHorizontalBlock"] {{
    align-items: center !important;
}}
.st-key-ciq_topbar input {{
    background-color: {input_bg} !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 10px !important;
    color: var(--ciq-text) !important;
    font-size: 0.88rem !important;
    height: 40px !important;
}}
.st-key-ciq_topbar input::placeholder,
[data-testid="stMain"] input::placeholder {{
    color: {t['text_muted']} !important;
    opacity: 0.9 !important;
}}
.st-key-ciq_topbar input:focus {{
    background-color: {input_focus_bg} !important;
    border-color: var(--ciq-blue) !important;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.14) !important;
}}
.st-key-ciq_topbar [data-baseweb="select"] > div,
[data-testid="stMain"] [data-baseweb="select"] > div {{
    background-color: {input_bg} !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 10px !important;
    min-height: 40px !important;
    color: var(--ciq-text) !important;
    font-size: 0.85rem !important;
}}
.st-key-ciq_topbar [data-baseweb="select"] > div div,
[data-testid="stMain"] [data-baseweb="select"] > div div,
.st-key-ciq_topbar [data-baseweb="select"] input,
[data-testid="stMain"] [data-baseweb="select"] input {{
    background-color: transparent !important;
    background: transparent !important;
}}
.st-key-ciq_topbar [data-baseweb="select"] span,
.st-key-ciq_topbar [data-baseweb="select"] div,
.st-key-ciq_topbar [data-baseweb="select"] svg,
[data-testid="stMain"] [data-baseweb="select"] svg {{
    color: var(--ciq-text) !important;
    fill: var(--ciq-text-secondary) !important;
}}
.st-key-ciq_topbar [data-baseweb="select"] button,
[data-testid="stMain"] [data-baseweb="select"] button {{
    background: transparent !important;
    border: none !important;
}}
/* Popover & theme buttons inside top bar */
.st-key-ciq_topbar .stButton > button,
.st-key-ciq_topbar [data-testid="stPopover"] button,
.st-key-ciq_topbar [data-testid="stPopover"] > div > button {{
    background-color: {header_btn_bg} !important;
    background-image: none !important;
    color: {header_btn_text} !important;
    border: 1px solid {toggle_track_border} !important;
    border-radius: 10px !important;
    height: 40px !important;
    min-height: 40px !important;
    padding: 0 0.78rem !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transition: border-color 0.15s ease, background-color 0.15s ease !important;
}}
.st-key-ciq_topbar .stButton > button span,
.st-key-ciq_topbar .stButton > button p,
.st-key-ciq_topbar .stButton > button svg,
.st-key-ciq_topbar [data-testid="stPopover"] button span,
.st-key-ciq_topbar [data-testid="stPopover"] button p,
.st-key-ciq_topbar [data-testid="stPopover"] button svg {{
    color: {header_btn_text} !important;
    fill: {header_btn_text} !important;
}}
.st-key-ciq_topbar .stButton > button:hover,
.st-key-ciq_topbar [data-testid="stPopover"] button:hover {{
    border-color: var(--ciq-blue) !important;
    background-color: {main_toggle_bg} !important;
    color: var(--ciq-text) !important;
}}
/* Dropdown menu list styling for dark mode */
[data-baseweb="popover"] ul,
[data-baseweb="menu"] {{
    background-color: {popover_bg} !important;
    color: var(--ciq-text) !important;
    border: 1px solid var(--ciq-border) !important;
}}
[data-baseweb="menu"] li {{
    color: var(--ciq-text) !important;
}}
[data-baseweb="menu"] li:hover {{
    background-color: {main_toggle_bg} !important;
}}

/* Notification items inside popover */
[data-testid="stPopoverBody"] {{
    background: {popover_bg} !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 14px !important;
    color: var(--ciq-text) !important;
}}
.ciq-notif-header {{
    font-size: 0.86rem;
    font-weight: 700;
    color: var(--ciq-text);
    padding-bottom: 0.5rem;
    margin-bottom: 0.55rem;
    border-bottom: 1px solid var(--ciq-border);
}}
.ciq-notif-item {{
    padding: 0.55rem 0.65rem;
    border-radius: 10px;
    background: var(--ciq-surface-alt);
    border: 1px solid var(--ciq-border);
    margin-bottom: 0.45rem;
    border-left: 3px solid var(--ciq-blue);
}}
.ciq-notif-item.green {{ border-left-color: #10B981; }}
.ciq-notif-item.orange {{ border-left-color: #F59E0B; }}
.ciq-notif-item.purple {{ border-left-color: #8B5CF6; }}
.ciq-notif-item.cyan {{ border-left-color: #06B6D4; }}
.ciq-notif-title {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--ciq-text);
}}
.ciq-notif-detail {{
    font-size: 0.76rem;
    color: var(--ciq-text-secondary);
    margin-top: 0.12rem;
    line-height: 1.35;
}}

/* ================================================================
   PAGE HEADING
   ================================================================ */
.ciq-page-head {{
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.75rem;
    margin: 0.15rem 0 1.15rem;
}}
.ciq-page-title {{
    font-size: 1.72rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--ciq-text);
    line-height: 1.18;
    margin: 0;
}}
.ciq-page-sub {{
    font-size: 0.92rem;
    color: var(--ciq-text-secondary);
    margin: 0.3rem 0 0;
    font-weight: 400;
}}
.ciq-head-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: var(--ciq-surface);
    border: 1px solid var(--ciq-border);
    border-radius: 999px;
    padding: 0.38rem 0.85rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--ciq-text-secondary);
    box-shadow: var(--ciq-shadow);
}}
.ciq-head-badge-dot {{
    width: 7px;
    height: 7px;
    border-radius: 999px;
    background: #10B981;
}}

/* ================================================================
   KPI CARDS (4-column SaaS grid)
   ================================================================ */
.ciq-kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1.1rem;
    margin-bottom: 1.25rem;
}}
.ciq-kpi-card {{
    background: var(--ciq-surface);
    border: 1px solid var(--ciq-border);
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: var(--ciq-shadow);
    position: relative;
    overflow: hidden;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}}
.ciq-kpi-card::before {{
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--card-accent, #3B82F6);
    opacity: 0.92;
}}
.ciq-kpi-card:hover {{
    transform: translateY(-2px);
    box-shadow: var(--ciq-shadow-hover);
    border-color: var(--ciq-border-strong);
}}
.ciq-kpi-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.85rem;
}}
.ciq-kpi-label {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--ciq-text-muted);
    letter-spacing: 0.01em;
}}
.ciq-kpi-icon {{
    width: 40px;
    height: 40px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}
.ciq-kpi-value {{
    font-size: 1.9rem;
    font-weight: 800;
    color: var(--ciq-text);
    letter-spacing: -0.03em;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}}
.ciq-kpi-footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-top: 0.65rem;
}}
.ciq-kpi-sub {{
    font-size: 0.77rem;
    color: var(--ciq-text-muted);
    font-weight: 500;
}}
.ciq-kpi-badge {{
    display: inline-flex;
    align-items: center;
    font-size: 0.73rem;
    font-weight: 600;
    padding: 0.18rem 0.52rem;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
}}
.ciq-kpi-badge.pos {{ background: {t['pos_bg']}; color: {t['pos_text']}; }}
.ciq-kpi-badge.neg {{ background: {t['neg_bg']}; color: {t['neg_text']}; }}
.ciq-kpi-badge.neu {{ background: {t['neu_bg']}; color: {t['neu_text']}; }}

/* ================================================================
   SEGMENT PROFILE CARDS (5-column responsive)
   ================================================================ */
.ciq-seg-grid {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1.25rem;
}}
@media (max-width: 1220px) {{
    .ciq-seg-grid {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }}
}}
@media (max-width: 820px) {{
    .ciq-seg-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}
@media (max-width: 520px) {{
    .ciq-seg-grid {{
        grid-template-columns: 1fr;
    }}
}}
.ciq-seg-card {{
    background: var(--ciq-surface);
    border: 1px solid var(--ciq-border);
    border-top: 3px solid var(--card-accent, #3B82F6);
    border-radius: 15px;
    padding: 1.15rem 1.2rem;
    box-shadow: var(--ciq-shadow);
    display: flex;
    flex-direction: column;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}}
.ciq-seg-card:hover {{
    transform: translateY(-2px);
    box-shadow: var(--ciq-shadow-hover);
}}
.ciq-seg-pill {{
    display: inline-flex;
    align-items: center;
    width: fit-content;
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.18rem 0.5rem;
    border-radius: 999px;
    margin-bottom: 0.5rem;
}}
.ciq-seg-name {{
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--ciq-text);
    line-height: 1.3;
    min-height: 2.4rem;
}}
.ciq-seg-count {{
    font-size: 1.7rem;
    font-weight: 800;
    color: var(--ciq-text);
    letter-spacing: -0.03em;
    font-variant-numeric: tabular-nums;
    margin-top: 0.35rem;
}}
.ciq-seg-share {{
    font-size: 0.76rem;
    color: var(--ciq-text-muted);
    font-weight: 500;
    margin-bottom: 0.65rem;
}}
.ciq-seg-metrics {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.35rem;
    padding: 0.55rem 0;
    border-top: 1px solid var(--ciq-border);
    border-bottom: 1px solid var(--ciq-border);
    margin-bottom: 0.65rem;
}}
.ciq-seg-m-label {{
    font-size: 0.65rem;
    color: var(--ciq-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}
.ciq-seg-m-val {{
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--ciq-text);
    font-variant-numeric: tabular-nums;
}}
.ciq-seg-action {{
    font-size: 0.78rem;
    color: var(--ciq-text-secondary);
    line-height: 1.42;
    margin-top: auto;
}}

/* ================================================================
   PREDICT RESULT & COMPARISON CARDS
   ================================================================ */
.ciq-result-card {{
    background: var(--ciq-surface);
    border: 1px solid var(--ciq-border);
    border-left: 4px solid var(--card-accent, #3B82F6);
    border-radius: 16px;
    padding: 1.3rem 1.4rem;
    box-shadow: var(--ciq-shadow);
    margin-bottom: 1rem;
}}
.ciq-result-kicker {{
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--ciq-text-muted);
}}
.ciq-result-title {{
    font-size: 1.38rem;
    font-weight: 800;
    color: var(--ciq-text);
    letter-spacing: -0.025em;
    margin: 0.25rem 0 0.5rem;
    line-height: 1.25;
}}
.ciq-result-chip {{
    display: inline-flex;
    align-items: center;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
}}
.ciq-result-action {{
    margin-top: 0.9rem;
    padding: 0.75rem 0.9rem;
    border-radius: 11px;
    background: var(--ciq-surface-alt);
    border: 1px solid var(--ciq-border);
    font-size: 0.84rem;
    color: var(--ciq-text-secondary);
    line-height: 1.45;
}}
.ciq-result-action strong {{
    color: var(--ciq-text);
    display: block;
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.2rem;
}}

.ciq-empty-state {{
    background: var(--ciq-surface);
    border: 1.5px dashed var(--ciq-border-strong);
    border-radius: 16px;
    padding: 2.2rem 1.5rem;
    text-align: center;
    box-shadow: var(--ciq-shadow);
}}
.ciq-empty-title {{
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--ciq-text);
    margin: 0.6rem 0 0.3rem;
}}
.ciq-empty-sub {{
    font-size: 0.85rem;
    color: var(--ciq-text-secondary);
    max-width: 340px;
    margin: 0 auto 1.1rem;
    line-height: 1.5;
}}
.ciq-legend-list {{
    display: flex;
    flex-direction: column;
    gap: 0.42rem;
    text-align: left;
    max-width: 300px;
    margin: 0 auto;
}}
.ciq-legend-row {{
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.8rem;
    color: var(--ciq-text-secondary);
}}
.ciq-legend-dot {{
    width: 9px;
    height: 9px;
    border-radius: 999px;
    flex-shrink: 0;
}}

.ciq-insight-list {{
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    margin-top: 0.25rem;
}}
.ciq-insight-item {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5rem 0.75rem;
    background: var(--ciq-surface-alt);
    border: 1px solid var(--ciq-border);
    border-radius: 10px;
    font-size: 0.82rem;
}}
.ciq-insight-item span:first-child {{ color: var(--ciq-text-secondary); }}
.ciq-insight-item span:last-child {{ font-weight: 700; color: var(--ciq-text); font-variant-numeric: tabular-nums; }}

/* ================================================================
   CHART CARDS, EXPANDERS, FORMS, TABS, INPUTS
   ================================================================ */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 16px !important;
    box-shadow: var(--ciq-shadow) !important;
    padding: 0.55rem 0.7rem 0.35rem !important;
}}
[data-testid="stVerticalBlockBorderWrapper"]:hover {{
    border-color: var(--ciq-border-strong) !important;
}}

/* Expander (Filters) */
[data-testid="stExpander"] {{
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 14px !important;
    box-shadow: var(--ciq-shadow) !important;
    margin-bottom: 1.15rem !important;
    overflow: hidden !important;
}}
[data-testid="stExpander"] summary {{
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    color: var(--ciq-text) !important;
    padding: 0.75rem 1.05rem !important;
}}
[data-testid="stExpander"] summary:hover {{
    background: var(--ciq-surface-alt) !important;
}}

/* Form container */
[data-testid="stForm"] {{
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border) !important;
    border-radius: 16px !important;
    padding: 1.25rem 1.4rem !important;
    box-shadow: var(--ciq-shadow) !important;
}}

/* General labels & text */
label, .stMarkdown p, [data-testid="stWidgetLabel"] p {{
    color: var(--ciq-text-secondary) !important;
}}
h1, h2, h3, h4 {{
    color: var(--ciq-text) !important;
    font-family: 'Inter', sans-serif !important;
}}

/* Primary & secondary buttons in main area */
[data-testid="stMain"] .stButton > button[kind="primary"],
[data-testid="stMain"] .stDownloadButton > button[kind="primary"],
[data-testid="stMain"] [data-testid="stFormSubmitButton"] > button {{
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%) !important;
    border: none !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25) !important;
    transition: transform 0.12s ease, box-shadow 0.12s ease !important;
}}
[data-testid="stMain"] .stButton > button[kind="primary"]:hover,
[data-testid="stMain"] .stDownloadButton > button[kind="primary"]:hover,
[data-testid="stMain"] [data-testid="stFormSubmitButton"] > button:hover {{
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.34) !important;
}}
[data-testid="stMain"] .stButton > button[kind="secondary"] {{
    background: var(--ciq-surface) !important;
    border: 1px solid var(--ciq-border-strong) !important;
    color: var(--ciq-text) !important;
    font-weight: 500 !important;
    border-radius: 10px !important;
}}
[data-testid="stMain"] .stButton > button[kind="secondary"]:hover {{
    border-color: var(--ciq-blue) !important;
    color: var(--ciq-blue) !important;
}}

/* Multiselect chips */
[data-baseweb="tag"] {{
    background-color: {tag_bg} !important;
    color: {tag_text} !important;
    border-radius: 7px !important;
    font-weight: 500 !important;
}}
[data-baseweb="tag"] span {{
    color: {tag_text} !important;
}}

/* Selectbox / input dark mode sync */
[data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] input[type="number"],
[data-testid="stMain"] input[type="text"] {{
    background-color: {input_bg} !important;
    color: var(--ciq-text) !important;
    border-color: var(--ciq-border) !important;
    border-radius: 10px !important;
}}

/* Tabs styling */
[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    gap: 0.35rem;
    background: {tab_bg};
    padding: 0.3rem;
    border-radius: 12px;
    border: 1px solid var(--ciq-border);
    width: fit-content;
    margin-bottom: 0.8rem;
}}
[data-testid="stTabs"] [data-baseweb="tab"] {{
    border-radius: 9px !important;
    padding: 0.45rem 0.95rem !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    color: var(--ciq-text-muted) !important;
    height: auto !important;
}}
[data-testid="stTabs"] [aria-selected="true"] {{
    background: var(--ciq-surface) !important;
    color: var(--ciq-text) !important;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08) !important;
}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {{
    display: none !important;
}}

/* Dataframe container */
[data-testid="stDataFrame"] {{
    border: 1px solid {table_border} !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}}

/* Section title inside pages */
.ciq-section-label {{
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--ciq-text);
    letter-spacing: -0.015em;
    margin: 0.6rem 0 0.6rem;
}}

/* Chart header text above plotly */
.ciq-chart-title {{
    font-size: 0.97rem;
    font-weight: 700;
    color: var(--ciq-text);
    letter-spacing: -0.015em;
    line-height: 1.25;
}}
.ciq-chart-sub {{
    font-size: 0.78rem;
    color: var(--ciq-text-muted);
    margin-top: 0.14rem;
    margin-bottom: 0.25rem;
}}

/* Footer strip */
.ciq-footer {{
    margin-top: 1.8rem;
    padding-top: 0.9rem;
    border-top: 1px solid var(--ciq-border);
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
    font-size: 0.76rem;
    color: var(--ciq-text-muted);
}}

/* ================================================================
   RESPONSIVE BREAKPOINTS
   ================================================================ */
@media (max-width: 1180px) {{
    .ciq-kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}
@media (max-width: 768px) {{
    .block-container {{
        padding: 0.6rem 0.9rem 1.8rem !important;
    }}
    .ciq-page-title {{
        font-size: 1.4rem;
    }}
    .ciq-kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.7rem;
    }}
    .ciq-kpi-card {{
        padding: 0.95rem 1rem;
    }}
    .ciq-kpi-value {{
        font-size: 1.42rem;
    }}
    .ciq-kpi-icon {{
        width: 34px;
        height: 34px;
    }}
}}
@media (max-width: 480px) {{
    .ciq-kpi-grid {{
        grid-template-columns: 1fr;
    }}
}}
</style>"""
    st.markdown(css, unsafe_allow_html=True)
