"""Design tokens, segment metadata, and constants for CustomerIQ."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROCESSED_DATA_PATH = BASE_DIR / "Data" / "processed_data.csv"
RAW_DATA_PATH = BASE_DIR / "Data" / "customer_segmentation.csv"

# Brand & segment palette: Blue, Purple, Cyan, Green, Orange
SEGMENT_COLORS = [
    "#3B82F6",  # Cluster 0 - Blue
    "#8B5CF6",  # Cluster 1 - Purple
    "#06B6D4",  # Cluster 2 - Cyan
    "#10B981",  # Cluster 3 - Green
    "#F59E0B",  # Cluster 4 - Orange
]

KPI_ACCENTS = {
    "customers": "#3B82F6",
    "income": "#8B5CF6",
    "spending": "#10B981",
    "response": "#F59E0B",
    "cyan": "#06B6D4",
}

SEGMENT_NAMES = {
    0: "High spenders, with partner",
    1: "Budget, with partner",
    2: "Budget, living alone",
    3: "High spenders, living alone",
    4: "Budget postgraduates, with partner",
}

SEGMENT_SHORT_NAMES = {
    0: "High Spend · Partner",
    1: "Budget · Partner",
    2: "Budget · Alone",
    3: "High Spend · Alone",
    4: "Budget PostGrad · Partner",
}

SEGMENT_ACTIONS = {
    0: "Offer premium bundles and loyalty rewards.",
    1: "Test low-cost offers before spending on campaigns.",
    2: "Try small single-person packs and web offers.",
    3: "Target first with new campaigns and early access.",
    4: "Promote family value packs and deals.",
}

CAT_COLS = ["Education", "Living_With"]

CHANNELS = {
    "NumWebPurchases": "Web",
    "NumCatalogPurchases": "Catalog",
    "NumStorePurchases": "Store",
    "NumDealsPurchases": "Deals",
}

PROFILE_FEATURES = [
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

RADAR_AXES = [
    "Income",
    "Total_Spending",
    "NumWebPurchases",
    "NumStorePurchases",
    "Total_Children",
    "Response",
]

FEATURE_LABELS = {
    "Income": "Income",
    "Total_Spending": "Total Spending",
    "Age": "Age",
    "Total_Children": "Total Children",
    "Recency": "Recency (Days)",
    "NumWebPurchases": "Web Purchases",
    "NumCatalogPurchases": "Catalog Purchases",
    "NumStorePurchases": "Store Purchases",
    "NumDealsPurchases": "Deal Purchases",
    "NumWebVisitsMonth": "Web Visits / Mo",
    "Customer_Tenure_Days": "Tenure (Days)",
    "Response": "Response Rate",
    "Complain": "Complaints",
}

NAV_ITEMS = [
    ("Overview", "Overview", ":material/space_dashboard:"),
    ("Segments", "Segments", ":material/donut_large:"),
    ("Predict", "Predict", ":material/auto_awesome:"),
    ("Data", "Data", ":material/table_chart:"),
]

THEMES = {
    "light": {
        "name": "light",
        "bg": "#F4F6FA",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "surface_hover": "#F1F5F9",
        "border": "#E5EAF2",
        "border_strong": "#CBD5E1",
        "text": "#0F172A",
        "text_secondary": "#475569",
        "text_muted": "#64748B",
        "grid": "#EEF2F7",
        "chip_bg": "#F1F5F9",
        "shadow": "0 1px 3px rgba(15, 23, 42, 0.04), 0 6px 18px rgba(15, 23, 42, 0.04)",
        "shadow_hover": "0 4px 12px rgba(15, 23, 42, 0.06), 0 12px 28px rgba(15, 23, 42, 0.07)",
        "hover_bg": "#0F172A",
        "hover_text": "#FFFFFF",
        "chart_paper": "rgba(0,0,0,0)",
        "chart_plot": "rgba(0,0,0,0)",
        "marker_outline": "#FFFFFF",
        "pos_bg": "#ECFDF5",
        "pos_text": "#047857",
        "neg_bg": "#FEF2F2",
        "neg_text": "#B91C1C",
        "neu_bg": "#EFF6FF",
        "neu_text": "#1D4ED8",
        "sidebar_bg_start": "#0B1221",
        "sidebar_bg_end": "#0F1B33",
        "sidebar_border": "rgba(148, 163, 184, 0.14)",
        "sidebar_text": "#E2E8F0",
        "sidebar_muted": "#94A3B8",
    },
    "dark": {
        "name": "dark",
        "bg": "#0B1120",
        "surface": "#111A2E",
        "surface_alt": "#162238",
        "surface_hover": "#1E2D47",
        "border": "#22314D",
        "border_strong": "#334769",
        "text": "#F1F5F9",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "grid": "#1E2C45",
        "chip_bg": "#1A2740",
        "shadow": "0 2px 10px rgba(0, 0, 0, 0.25)",
        "shadow_hover": "0 8px 26px rgba(0, 0, 0, 0.38)",
        "hover_bg": "#E2E8F0",
        "hover_text": "#0F172A",
        "chart_paper": "rgba(0,0,0,0)",
        "chart_plot": "rgba(0,0,0,0)",
        "marker_outline": "#111A2E",
        "pos_bg": "rgba(16, 185, 129, 0.16)",
        "pos_text": "#34D399",
        "neg_bg": "rgba(239, 68, 68, 0.16)",
        "neg_text": "#F87171",
        "neu_bg": "rgba(59, 130, 246, 0.16)",
        "neu_text": "#60A5FA",
        "sidebar_bg_start": "#070C17",
        "sidebar_bg_end": "#0B1325",
        "sidebar_border": "rgba(148, 163, 184, 0.12)",
        "sidebar_text": "#E2E8F0",
        "sidebar_muted": "#94A3B8",
    },
}


def hex_to_rgba(hex_color: str, alpha: float = 0.14) -> str:
    """Convert a hex color string to an rgba CSS string."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def get_theme(mode: str) -> dict:
    """Return the theme dictionary for the given mode."""
    return THEMES["dark" if mode == "dark" else "light"]
