from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent.parent

st.set_page_config(page_title="CustomerIQ", page_icon="📊", layout="wide")

COLORS = ["#4F46E5", "#0EA5E9", "#F59E0B", "#EC4899", "#10B981"]

ACTIONS = {
    0: "Offer premium bundles and loyalty rewards.",
    1: "Test low-cost offers before spending on campaigns.",
    2: "Try small single-person packs and web offers.",
    3: "Target first with new campaigns and early access.",
    4: "Promote family value packs and deals.",
}

MOBILE = "Mobi" in (st.context.headers.get("User-Agent") or "")
CATS = ["Education", "Living_With"]
CHANNELS = {
    "NumWebPurchases": "Web",
    "NumCatalogPurchases": "Catalog",
    "NumStorePurchases": "Store",
    "NumDealsPurchases": "Deals",
}


@st.cache_resource
def build():
    df = pd.read_csv(BASE_DIR / "Data" / "processed_data.csv")
    X = pd.get_dummies(df, columns=CATS, dtype=float)
    scaler = StandardScaler().fit(X)
    pca = PCA(n_components=3, random_state=42)
    Z = pca.fit_transform(scaler.transform(X))
    labels = AgglomerativeClustering(n_clusters=5, linkage="ward").fit_predict(Z)
    knn = KNeighborsClassifier(n_neighbors=15).fit(Z, labels)

    df["Cluster"] = labels
    df[["PC1", "PC2", "PC3"]] = Z
    names = {
        0: "High spenders, with partner",
        1: "Budget, with partner",
        2: "Budget, living alone",
        3: "High spenders, living alone",
        4: "Budget postgraduates, with partner",
    }
    df["Segment"] = df["Cluster"].map(names)
    return df, list(X.columns), scaler, pca, knn, names


df, cols, scaler, pca, knn, names = build()
order = [names[c] for c in sorted(names)]
cmap = dict(zip(order, COLORS))


def hex_to_rgba(hex_color, alpha=0.14):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# Global Font, Clean SaaS UI, Hide Pin Icons, Disable Copy/Select
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #F4F6FB !important;
    -webkit-user-select: none !important;
    -moz-user-select: none !important;
    -ms-user-select: none !important;
    user-select: none !important;
}

input, textarea {
    -webkit-user-select: text !important;
    -moz-user-select: text !important;
    user-select: text !important;
}

/* Remove heading anchor / pin icon */
[data-testid="stHeaderActionElements"],
.stHeadingWithActionElements a,
h1 a, h2 a, h3 a, h4 a,
.header-anchor {
    display: none !important;
}

.block-container {
    padding: 3.6rem 2.2rem 2.5rem;
    max-width: 1400px;
}

/* Page Header */
.page-header {
    background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%);
    border: 1px solid #E2E8F0;
    border-radius: 18px;
    padding: 1.4rem 1.8rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 2px 12px rgba(15, 23, 42, 0.04);
}
.page-header h1 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    margin: 0;
    padding: 0;
    font-size: 1.95rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.03em;
    line-height: 1.2;
}
.page-header p {
    color: #475569;
    margin: 0.35rem 0 0;
    font-size: 0.94rem;
    font-weight: 400;
}

/* Clean White KPI Cards */
.grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 1.1rem;
    margin-bottom: 1.35rem;
}
.box {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.box:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
}
.box .kpi-label {
    display: block;
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748B;
}
.box b {
    display: block;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 2rem;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.25;
    letter-spacing: -0.03em;
    margin: 0.3rem 0 0.25rem;
}
.box .note {
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 500;
    color: #475569;
    background: #F1F5F9;
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
}
.box strong {
    display: block;
    min-height: 2.6rem;
    font-size: 0.92rem;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.3;
}
.box p {
    font-size: 0.83rem;
    line-height: 1.45;
    color: #475569;
    margin: 0.65rem 0 0;
}

/* Chart Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border-radius: 16px !important;
    border: 1px solid #E2E8F0 !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
    padding: 0.3rem 0.5rem;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
    margin-bottom: 1rem;
}

@media (max-width: 640px) {
    .block-container { padding: 3.4rem 0.75rem 1.5rem; }
    .page-header { padding: 1.1rem 1.2rem; }
    .page-header h1 { font-size: 1.5rem; }
    .grid { grid-template-columns: repeat(2, 1fr); gap: 0.65rem; }
    .box { padding: 0.9rem; }
    .box b { font-size: 1.4rem; }
}
</style>""",
    unsafe_allow_html=True,
)

# Disable copy, cut, right-click outside form inputs
components.html(
    """<script>
    const doc = window.parent.document;
    ['copy', 'cut', 'contextmenu'].forEach(evt => {
        doc.addEventListener(evt, function(e) {
            const tag = e.target.tagName ? e.target.tagName.toLowerCase() : '';
            if (tag !== 'input' && tag !== 'textarea') {
                e.preventDefault();
            }
        });
    });
    </script>""",
    height=0,
    width=0,
)


def title(head, sub):
    st.markdown(
        f'<div class="page-header"><h1>{head}</h1><p>{sub}</p></div>',
        unsafe_allow_html=True,
    )


def boxes(items):
    html = "".join(
        f'<div class="box" style="border-left-color:{c}">{inner}</div>' for c, inner in items
    )
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def show(fig, name, height=400, where=st):
    fig.update_layout(
        height=height,
        title=dict(
            text=name,
            font=dict(family="Plus Jakarta Sans, sans-serif", size=15.5, color="#0F172A"),
            x=0.01,
            y=0.96,
        ),
        font=dict(family="Inter, sans-serif", size=12, color="#334155"),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=16, r=24, t=58, b=36),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_color="#FFFFFF",
            font_family="Inter, sans-serif",
            font_size=12,
        ),
        legend=dict(
            orientation="h",
            y=-0.22,
            x=0,
            title_text="",
            font=dict(size=11, color="#475569"),
        ),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, automargin=True, tickfont=dict(color="#475569"))
    fig.update_yaxes(gridcolor="#F1F5F9", zeroline=False, automargin=True, tickfont=dict(color="#475569"))

    if MOBILE:
        # Mobile par toolbar hide aur touch-zoom disable taaki scroll smooth rahe
        fig.update_layout(
            height=min(height, 420),
            title_font_size=14,
            font_size=10,
            dragmode=False,
            margin=dict(l=8, r=16, t=48, b=32),
            legend=dict(orientation="h", yanchor="top", y=-0.26, x=0),
        )
        fig.update_xaxes(fixedrange=True)
        fig.update_yaxes(fixedrange=True)
        chart_config = {"displayModeBar": False, "scrollZoom": False}
    else:
        chart_config = {
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
        }

    with where.container(border=True):
        st.plotly_chart(
            fig,
            theme=None,
            use_container_width=True,
            config=chart_config,
        )


def filters(key):
    with st.expander("Filters", expanded=False):
        a, b, c = st.columns([2, 1, 1])
        segs = a.multiselect("Segment", order, order, key=key + "s")
        edus = sorted(df.Education.unique())
        lives = sorted(df.Living_With.unique())
        edu = b.multiselect("Education", edus, edus, key=key + "e")
        live = c.multiselect("Living with", lives, lives, key=key + "l")
    view = df[df.Segment.isin(segs) & df.Education.isin(edu) & df.Living_With.isin(live)]
    if view.empty:
        st.info("No customers match. Select more options in Filters.")
        st.stop()
    return view


def overview():
    title("Customer overview", "Who your customers are, what they spend, and how they respond.")
    view = filters("o")

    def kpi(label, value, note):
        return f"<span class='kpi-label'>{label}</span><b>{value}</b><span class='note'>{note}</span>"

    def delta(col):
        return f"{view[col].mean() / df[col].mean() - 1:+.1%} vs all customers"

    boxes([
        (COLORS[0], kpi("Customers", f"{len(view):,}", f"{len(view) / len(df):.0%} of total")),
        (COLORS[1], kpi("Average income", f"{view.Income.mean():,.0f}", delta("Income"))),
        (COLORS[2], kpi("Average spending", f"{view.Total_Spending.mean():,.0f}", delta("Total_Spending"))),
        (COLORS[3], kpi("Campaign response", f"{view.Response.mean():.1%}", delta("Response"))),
    ])

    a, b = st.columns([1, 1.15], gap="medium")
    donut = px.pie(
        view,
        names="Segment",
        hole=0.68,
        color="Segment",
        color_discrete_map=cmap,
        category_orders={"Segment": order},
    )
    donut.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(size=12, color="#FFFFFF"),
        marker=dict(line=dict(color="#FFFFFF", width=2.5)),
    )
    donut.add_annotation(
        text=f"<b style='font-size:22px;color:#0F172A'>{len(view):,}</b><br><span style='font-size:11px;color:#64748B'>customers</span>",
        showarrow=False,
    )
    show(donut, "Segment share", height=390, where=a)

    total = view.groupby("Segment", as_index=False).Total_Spending.sum().sort_values("Total_Spending")
    spend = px.bar(
        total,
        x="Total_Spending",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=cmap,
        text_auto=".3s",
    )
    spend.update_traces(marker_cornerradius=8, textposition="outside", cliponaxis=False)
    spend.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
    spend.update_xaxes(showgrid=True, gridcolor="#F1F5F9", automargin=True, range=[0, total["Total_Spending"].max() * 1.25])
    show(spend, "Total spending by segment", height=390, where=b)

    a, b = st.columns(2, gap="medium")
    ch = view.groupby("Segment")[list(CHANNELS)].mean().rename(columns=CHANNELS).reset_index()
    bar = px.bar(
        ch.melt("Segment", var_name="Channel", value_name="Purchases"),
        x="Channel",
        y="Purchases",
        color="Segment",
        barmode="group",
        color_discrete_map=cmap,
    )
    bar.update_traces(marker_cornerradius=5)
    bar.update_layout(xaxis_title="", yaxis_title="Avg purchases")
    show(bar, "Average purchases by channel", height=400, where=a)

    resp = view.groupby("Segment", as_index=False).Response.mean().sort_values("Response")
    rb = px.bar(
        resp,
        x="Response",
        y="Segment",
        orientation="h",
        color="Segment",
        color_discrete_map=cmap,
        text_auto=".1%",
    )
    rb.update_traces(marker_cornerradius=8, textposition="outside", cliponaxis=False)
    rb.update_layout(showlegend=False, xaxis_tickformat=".0%", yaxis_title="", xaxis_title="")
    rb.update_xaxes(showgrid=True, gridcolor="#F1F5F9", automargin=True, range=[0, resp["Response"].max() * 1.28])
    show(rb, "Campaign response rate", height=400, where=b)

    sc = px.scatter(
        view,
        x="Total_Spending",
        y="Income",
        color="Segment",
        color_discrete_map=cmap,
        opacity=0.68,
    )
    sc.update_traces(marker=dict(size=7, line=dict(width=0.5, color="#FFFFFF")))
    show(sc, "Income vs spending", height=540)

    fig = px.scatter_3d(
        view,
        x="PC1",
        y="PC2",
        z="PC3",
        color="Segment",
        color_discrete_map=cmap,
        opacity=0.78,
    )
    fig.update_traces(marker=dict(size=3.5))
    fig.update_layout(
        scene=dict(
            xaxis=dict(gridcolor="#E2E8F0", showbackground=False),
            yaxis=dict(gridcolor="#E2E8F0", showbackground=False),
            zaxis=dict(gridcolor="#E2E8F0", showbackground=False),
        )
    )
    show(fig, "Clusters in 3D (PCA)", height=650)


def segments():
    title("Segment profiles", "Compare the five groups side by side.")
    boxes([
        (
            COLORS[i],
            f"<strong>{names[i]}</strong><b>{(df.Cluster == i).sum():,}</b>"
            f"<span class='note'>customers</span><p>{ACTIONS[i]}</p>",
        )
        for i in range(5)
    ])
    feats = [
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
    means = df.groupby("Segment")[feats].mean().loc[order]

    a, b = st.columns([2, 3], gap="medium")
    axes = ["Income", "Total_Spending", "NumWebPurchases", "NumStorePurchases", "Total_Children", "Response"]
    scaled = means[axes] / means[axes].max()
    radar = go.Figure()
    for seg in order:
        v = scaled.loc[seg].tolist()
        radar.add_scatterpolar(
            r=v + v[:1],
            theta=axes + axes[:1],
            name=seg,
            line=dict(color=cmap[seg], width=2.5),
            fill="toself",
            fillcolor=hex_to_rgba(cmap[seg], 0.1),
        )
    radar.update_layout(
        polar=dict(
            bgcolor="#FFFFFF",
            radialaxis=dict(visible=True, range=[0, 1.05], gridcolor="#E2E8F0"),
            angularaxis=dict(gridcolor="#E2E8F0"),
        )
    )
    show(radar, "Shape of each segment (1 = highest)", 560, a)

    table = means.T
    z = table.sub(table.mean(axis=1), axis=0).div(table.std(axis=1), axis=0)
    heat = px.imshow(z, color_continuous_scale="RdBu_r", aspect="auto")
    heat.update_traces(text=table.round(2).values, texttemplate="%{text}", textfont=dict(size=11))
    heat.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="")
    heat.update_xaxes(automargin=True, tickangle=-45 if MOBILE else 0)
    heat.update_yaxes(automargin=True)
    if MOBILE:
        heat.update_traces(texttemplate=None)
    show(heat, "Averages (colour compares within a row)", 560, b)

    feat = st.selectbox("Compare distribution of", feats)
    box = px.box(
        df,
        x="Segment",
        y=feat,
        color="Segment",
        color_discrete_map=cmap,
        category_orders={"Segment": order},
    )
    box.update_layout(showlegend=False, xaxis_title="")
    show(box, feat.replace("_", " "), 460)


def predict():
    title("Predict a segment", "Enter a customer's details to see which group they are closest to.")
    left, right = st.columns([3, 2], gap="large")
    with left, st.form("new"):
        st.subheader("About the customer")
        a, b = st.columns(2)
        row = {
            "Education": a.selectbox("Education", sorted(df.Education.unique())),
            "Living_With": b.selectbox("Living with", sorted(df.Living_With.unique())),
            "Age": a.slider("Age", 18, 89, 45),
            "Total_Children": b.slider("Children at home", 0, 3, 1),
            "Income": a.number_input("Income", 0, 599999, 50000, step=1000),
            "Customer_Tenure_Days": b.slider("Days as customer", 0, 700, 350),
        }
        st.subheader("Buying behaviour")
        a, b = st.columns(2)
        row.update({
            "Total_Spending": a.number_input("Total spending", 0, 3000, 500, step=50),
            "Recency": b.slider("Days since last purchase", 0, 99, 30),
            "NumWebPurchases": a.slider("Web purchases", 0, 30, 4),
            "NumCatalogPurchases": b.slider("Catalog purchases", 0, 30, 2),
            "NumStorePurchases": a.slider("Store purchases", 0, 15, 5),
            "NumDealsPurchases": b.slider("Deal purchases", 0, 15, 2),
            "NumWebVisitsMonth": a.slider("Web visits per month", 0, 20, 5),
            "Response": int(a.toggle("Accepted last campaign")),
            "Complain": int(b.toggle("Has complained")),
        })
        clicked = st.form_submit_button("Predict segment", type="primary", use_container_width=True)

    with right:
        if not clicked:
            st.info("Fill in the details and select Predict segment. The result appears here.")
            return
        new = pd.get_dummies(pd.DataFrame([row]), columns=CATS, dtype=float)
        point = pca.transform(scaler.transform(new.reindex(columns=cols, fill_value=0)))
        proba = knn.predict_proba(point)[0]
        pred = int(knn.classes_[proba.argmax()])
        boxes([
            (
                COLORS[pred],
                f"<span class='kpi-label'>Closest segment</span><b style='font-size:1.45rem'>{names[pred]}</b>"
                f"<span class='note'>{proba.max():.0%} of the 15 most similar customers are in it</span>"
                f"<p><b style='font-size:0.9rem;margin-bottom:0.15rem'>Suggested action</b>{ACTIONS[pred]}</p>",
            )
        ])
        match = pd.DataFrame({"Segment": [names[int(c)] for c in knn.classes_], "Share": proba})
        mb = px.bar(
            match,
            x="Share",
            y="Segment",
            orientation="h",
            color="Segment",
            color_discrete_map=cmap,
            text_auto=".0%",
        )
        mb.update_traces(marker_cornerradius=8, textposition="outside", cliponaxis=False)
        mb.update_layout(showlegend=False, xaxis_tickformat=".0%", yaxis_title="", xaxis_title="")
        mb.update_xaxes(automargin=True, range=[0, match["Share"].max() * 1.25])
        show(mb, "Similar customers by segment", 300)

        pos = px.scatter(
            df,
            x="Total_Spending",
            y="Income",
            color="Segment",
            color_discrete_map=cmap,
            opacity=0.28,
        )
        pos.add_scatter(
            x=[row["Total_Spending"]],
            y=[row["Income"]],
            mode="markers",
            name="This customer",
            marker=dict(symbol="star", size=22, color="#EF4444", line=dict(width=1.5, color="#FFFFFF")),
        )
        pos.update_layout(showlegend=False)
        show(pos, "Where this customer sits (star)", 380)


def data():
    title("Customer data", "Filter and download the segmented customers.")
    out = filters("d").drop(columns=["PC1", "PC2", "PC3"])
    st.dataframe(out, hide_index=True, use_container_width=True, height=600)
    st.download_button("Download CSV", out.to_csv(index=False), "segments.csv", "text/csv", type="primary")


st.navigation([
    st.Page(overview, title="Overview", icon=":material/dashboard:", default=True),
    st.Page(segments, title="Segments", icon=":material/groups:"),
    st.Page(predict, title="Predict", icon=":material/person_search:"),
    st.Page(data, title="Data", icon=":material/table:"),
], position="top").run()
