"""
app.py  —  India Taxpayer Analytics & Forecasting System
----------------------------------------------------------
Run with:  streamlit run app.py
"""

import os
import io
import warnings
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────
DATA    = os.path.join(os.path.dirname(__file__), "data", "processed")
MODELS  = os.path.join(os.path.dirname(__file__), "models")

# ── Page config ────────────────────────────────────────────
st.set_page_config(
    page_title="India Taxpayer Analytics",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .main { background: #f0f2f6; }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        border-left: 4px solid #1a3a5c;
        margin-bottom: 10px;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #1a3a5c; }
    .metric-label { font-size: 0.82rem; color: #666; margin-top: 4px; }
    .section-header {
        font-size: 1.4rem; font-weight: 700;
        color: #1a3a5c; margin: 18px 0 10px;
        border-bottom: 2px solid #f5a623;
        padding-bottom: 6px;
    }
    .stSidebar { background: #1a3a5c !important; }
    .stSidebar .stRadio label { color: white !important; }
    .stSidebar h1, .stSidebar h2, .stSidebar h3 { color: white !important; }
</style>
""", unsafe_allow_html=True)

# ── Data loaders ────────────────────────────────────────────
@st.cache_data
def load_data():
    files = {
        "tax":    "direct_tax_collection.csv",
        "pan":    "pan_statistics.csv",
        "itr22":  "itr_statistics_2022.csv",
        "itr23":  "itr_statistics_2023.csv",
        "master": "master_taxpayer_dataset.csv",
        "pan_ts": "pan_growth_timeseries.csv",
    }
    dfs = {}
    for key, fname in files.items():
        path = os.path.join(DATA, fname)
        if os.path.exists(path):
            dfs[key] = pd.read_csv(path)
        else:
            dfs[key] = pd.DataFrame()
    return dfs


@st.cache_data
def load_forecasts():
    targets = ["net_tax_collection", "pan_allotment", "itr_filing"]
    out = {}
    for t in targets:
        path = os.path.join(DATA, f"forecast_{t}.csv")
        if os.path.exists(path):
            out[t] = pd.read_csv(path)
    return out


COLORS = {
    "navy":   "#1a3a5c",
    "orange": "#f5a623",
    "red":    "#e84545",
    "green":  "#2ecc71",
    "purple": "#9b59b6",
}

PLOTLY_TEMPLATE = dict(
    layout=go.Layout(
        font_family="Inter",
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
)


def metric_card(label: str, value: str, col):
    col.markdown(
        f"""<div class="metric-card">
                <div class="metric-value">{value}</div>
                <div class="metric-label">{label}</div>
            </div>""",
        unsafe_allow_html=True,
    )


def download_btn(df: pd.DataFrame, filename: str, label: str = "⬇ Download CSV"):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv, file_name=filename, mime="text/csv")


# ════════════════════════════════════════════════════════════
# Sidebar navigation
# ════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🇮🇳 India Taxpayer\nAnalytics System")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        [
            "🏠 Home Dashboard",
            "📈 Direct Tax Analytics",
            "🪪 PAN Analytics",
            "📋 ITR Analytics",
            "🗺 State-wise Analysis",
            "🤖 ML Forecasting",
        ],
    )
    st.markdown("---")
    st.markdown("**Data Range:** FY 2000-01 to 2024-25")
    st.markdown("**Source:** Income Tax Department, India")
    st.markdown("**Model:** Linear | Poly | Random Forest")
    st.markdown("---")
    uploaded = st.file_uploader("📂 Upload your own CSV", type=["csv"])
    if uploaded:
        custom_df = pd.read_csv(uploaded)
        st.success(f"Loaded {len(custom_df)} rows")
        st.dataframe(custom_df.head())

dfs = load_data()
forecasts = load_forecasts()

# ════════════════════════════════════════════════════════════
# PAGE 1 — Home Dashboard
# ════════════════════════════════════════════════════════════
if page == "🏠 Home Dashboard":
    st.title("🇮🇳 India Taxpayer Analytics & Forecasting")
    st.markdown("##### Comprehensive analysis of India's direct tax ecosystem (FY 2000-01 → 2024-25)")

    tax    = dfs.get("tax",    pd.DataFrame())
    master = dfs.get("master", pd.DataFrame())

    if not tax.empty:
        latest = tax.iloc[-1]
        yoy    = tax["net_collection_cr"].pct_change().iloc[-1] * 100

        c1, c2, c3, c4 = st.columns(4)
        metric_card("Net Tax Collection FY24-25",  f"₹{latest['net_collection_cr']/1e5:.2f}L Cr",  c1)
        metric_card("Gross Collection FY24-25",    f"₹{latest['gross_collection_cr']/1e5:.2f}L Cr", c2)
        metric_card("YoY Growth",                  f"{yoy:.1f}%",                                   c3)
        metric_card("Tax-to-GDP Ratio",            f"{latest['tax_to_gdp_pct']:.2f}%",              c4)

        pan = dfs.get("pan", pd.DataFrame())
        itr23 = dfs.get("itr23", pd.DataFrame())
        if not pan.empty:
            total_pan = pan["total_pan"].sum()
        else:
            total_pan = 0
        if not itr23.empty:
            total_itr = itr23["number_of_returns"].sum()
        else:
            total_itr = 0

        c5, c6, c7, c8 = st.columns(4)
        metric_card("Total PAN Allotted",          f"{total_pan/1e7:.1f} Cr",   c5)
        metric_card("ITR Filed AY 2023-24",        f"{total_itr/1e7:.2f} Cr",   c6)
        metric_card("Corporate Tax FY24-25",       f"₹{latest['corporate_tax_cr']/1e5:.2f}L Cr",   c7)
        metric_card("Personal Tax FY24-25",        f"₹{latest['personal_income_tax_cr']/1e5:.2f}L Cr", c8)

    st.markdown("---")
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<p class="section-header">Net Tax Collection (25 Years)</p>', unsafe_allow_html=True)
        if not tax.empty:
            fig = px.area(tax, x="financial_year", y="net_collection_cr",
                          color_discrete_sequence=[COLORS["navy"]])
            fig.update_layout(template="plotly_white", xaxis_title="", yaxis_title="₹ Crore",
                              showlegend=False, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown('<p class="section-header">PAN vs ITR Trend</p>', unsafe_allow_html=True)
        if not master.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=master["financial_year"], y=master["pan_allotted_cr"],
                                     name="PAN Allotted (Cr)", line=dict(color=COLORS["navy"], width=2.5)))
            fig.add_trace(go.Scatter(x=master["financial_year"], y=master["itr_filed_cr"],
                                     name="ITR Filed (Cr)", line=dict(color=COLORS["orange"], width=2.5, dash="dash")))
            fig.update_layout(template="plotly_white", xaxis_tickangle=-45, legend=dict(orientation="h"))
            st.plotly_chart(fig, use_container_width=True)

    if not master.empty:
        st.markdown('<p class="section-header">Consolidated Dataset Preview</p>', unsafe_allow_html=True)
        st.dataframe(master, use_container_width=True, height=250)
        download_btn(master, "master_taxpayer_dataset.csv")


# ════════════════════════════════════════════════════════════
# PAGE 2 — Direct Tax Analytics
# ════════════════════════════════════════════════════════════
elif page == "📈 Direct Tax Analytics":
    st.title("📈 Direct Tax Analytics")
    tax = dfs.get("tax", pd.DataFrame())

    if tax.empty:
        st.error("Dataset not found. Run `python src/generate_data.py` first.")
        st.stop()

    # Filters
    years = tax["financial_year"].tolist()
    start, end = st.select_slider("Select Year Range", options=years, value=(years[0], years[-1]))
    mask = (tax["financial_year"] >= start) & (tax["financial_year"] <= end)
    filtered = tax[mask]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<p class="section-header">Gross vs Net Collection</p>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=filtered["financial_year"], y=filtered["gross_collection_cr"] / 1e5,
                             name="Gross", marker_color=COLORS["navy"]))
        fig.add_trace(go.Bar(x=filtered["financial_year"], y=filtered["net_collection_cr"] / 1e5,
                             name="Net", marker_color=COLORS["orange"]))
        fig.update_layout(barmode="group", template="plotly_white", xaxis_tickangle=-45,
                          yaxis_title="Lakh Crore ₹", legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<p class="section-header">Corporate vs Personal Tax</p>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=filtered["financial_year"], y=filtered["corporate_tax_cr"] / 1e5,
                                 name="Corporate", fill="tozeroy", line=dict(color=COLORS["navy"])))
        fig.add_trace(go.Scatter(x=filtered["financial_year"], y=filtered["personal_income_tax_cr"] / 1e5,
                                 name="Personal", fill="tozeroy", line=dict(color=COLORS["red"])))
        fig.update_layout(template="plotly_white", xaxis_tickangle=-45,
                          yaxis_title="Lakh Crore ₹", legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.markdown('<p class="section-header">Tax-to-GDP Ratio</p>', unsafe_allow_html=True)
        fig = px.line(filtered, x="financial_year", y="tax_to_gdp_pct",
                      markers=True, color_discrete_sequence=[COLORS["orange"]])
        fig.update_layout(template="plotly_white", xaxis_tickangle=-45, yaxis_title="%")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.markdown('<p class="section-header">Refunds vs Gross Collection</p>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=filtered["financial_year"], y=filtered["gross_collection_cr"] / 1e5,
                             name="Gross", marker_color=COLORS["navy"]))
        fig.add_trace(go.Bar(x=filtered["financial_year"], y=filtered["refunds_cr"] / 1e5,
                             name="Refunds", marker_color=COLORS["red"]))
        fig.update_layout(barmode="overlay", template="plotly_white", xaxis_tickangle=-45,
                          yaxis_title="Lakh Crore ₹", legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Full Dataset")
    st.dataframe(filtered, use_container_width=True)
    download_btn(filtered, "direct_tax_filtered.csv")


# ════════════════════════════════════════════════════════════
# PAGE 3 — PAN Analytics
# ════════════════════════════════════════════════════════════
elif page == "🪪 PAN Analytics":
    st.title("🪪 PAN Allotment Analytics")
    pan = dfs.get("pan", pd.DataFrame())

    if pan.empty:
        st.error("PAN dataset not found. Run `python src/generate_data.py` first.")
        st.stop()

    total_pan = pan["total_pan"].sum()
    total_male = pan["male"].sum()
    total_female = pan["female"].sum()
    total_other = pan["third_gender"].sum()

    c1, c2, c3, c4 = st.columns(4)
    metric_card("Total PAN Allotted",  f"{total_pan/1e7:.2f} Cr", c1)
    metric_card("Male Holders",        f"{total_male/1e7:.2f} Cr ({total_male/total_pan*100:.1f}%)", c2)
    metric_card("Female Holders",      f"{total_female/1e7:.2f} Cr ({total_female/total_pan*100:.1f}%)", c3)
    metric_card("Third Gender",        f"{total_other:,.0f}", c4)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown('<p class="section-header">Gender Distribution</p>', unsafe_allow_html=True)
        fig = px.pie(values=[total_male, total_female, total_other],
                     names=["Male", "Female", "Third Gender"],
                     color_discrete_sequence=[COLORS["navy"], COLORS["red"], COLORS["orange"]],
                     hole=0.55)
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    with c_right:
        st.markdown('<p class="section-header">Entity-wise Distribution (All India)</p>', unsafe_allow_html=True)
        entity_totals = {
            "Individual":    pan["individual"].sum(),
            "HUF":           pan["huf"].sum(),
            "Company":       pan["company"].sum(),
            "Others":        pan["other_entity"].sum(),
        }
        fig = px.pie(values=list(entity_totals.values()), names=list(entity_totals.keys()),
                     color_discrete_sequence=[COLORS["navy"], COLORS["orange"], COLORS["red"], COLORS["green"]],
                     hole=0.5)
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<p class="section-header">Top 15 States / UTs by PAN Allotment</p>', unsafe_allow_html=True)
    top15 = pan.nlargest(15, "total_pan")
    fig = px.bar(top15, x="total_pan", y="state_ut", orientation="h",
                 color="total_pan", color_continuous_scale=["#d0e4f7", COLORS["navy"]],
                 labels={"total_pan": "Total PAN", "state_ut": "State / UT"})
    fig.update_layout(template="plotly_white", yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    # Age distribution
    st.markdown('<p class="section-header">Age-wise PAN Distribution (All India)</p>', unsafe_allow_html=True)
    age_cols = [c for c in pan.columns if c.startswith("age_")]
    age_totals = pan[age_cols].sum().reset_index()
    age_totals.columns = ["Age Group", "Count"]
    age_totals["Age Group"] = age_totals["Age Group"].str.replace("age_", "").str.replace("_", " ").str.title()
    fig = px.bar(age_totals, x="Age Group", y="Count",
                 color_discrete_sequence=[COLORS["navy"]])
    fig.update_layout(template="plotly_white", yaxis_title="PAN Holders")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    download_btn(pan, "pan_statistics.csv")


# ════════════════════════════════════════════════════════════
# PAGE 4 — ITR Analytics
# ════════════════════════════════════════════════════════════
elif page == "📋 ITR Analytics":
    st.title("📋 Income Tax Return Analytics")
    itr22 = dfs.get("itr22", pd.DataFrame())
    itr23 = dfs.get("itr23", pd.DataFrame())

    if itr22.empty or itr23.empty:
        st.error("ITR datasets not found. Run `python src/generate_data.py` first.")
        st.stop()

    ay_choice = st.radio("Select Assessment Year", ["AY 2022-23", "AY 2023-24", "Compare Both"], horizontal=True)

    if ay_choice == "AY 2022-23":
        df = itr22
    elif ay_choice == "AY 2023-24":
        df = itr23
    else:
        df = None

    if df is not None:
        c1, c2, c3 = st.columns(3)
        metric_card("Total Returns Filed",   f"{df['number_of_returns'].sum()/1e7:.2f} Cr",    c1)
        metric_card("Total Income Assessed", f"₹{df['total_income_cr'].sum()/1e5:.1f}L Cr",   c2)
        metric_card("Total Tax Collected",   f"₹{df['total_tax_cr'].sum()/1e5:.2f}L Cr",       c3)

        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown('<p class="section-header">Returns by Income Slab</p>', unsafe_allow_html=True)
            fig = px.bar(df, x="income_slab", y="number_of_returns",
                         color_discrete_sequence=[COLORS["navy"]])
            fig.update_layout(template="plotly_white", xaxis_tickangle=-20)
            st.plotly_chart(fig, use_container_width=True)

        with c_right:
            st.markdown('<p class="section-header">Tax Collected by Slab</p>', unsafe_allow_html=True)
            fig = px.bar(df, x="income_slab", y="total_tax_cr",
                         color_discrete_sequence=[COLORS["orange"]])
            fig.update_layout(template="plotly_white", xaxis_tickangle=-20)
            st.plotly_chart(fig, use_container_width=True)

    else:  # Compare Both
        st.markdown('<p class="section-header">Year-on-Year Comparison</p>', unsafe_allow_html=True)
        combined = pd.concat([itr22, itr23])
        fig = px.bar(combined, x="income_slab", y="number_of_returns", color="assessment_year",
                     barmode="group",
                     color_discrete_sequence=[COLORS["navy"], COLORS["orange"]])
        fig.update_layout(template="plotly_white", xaxis_tickangle=-20, legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('<p class="section-header">Tax Share by Income Slab (AY 2023-24)</p>', unsafe_allow_html=True)
        fig = px.pie(itr23, values="total_tax_cr", names="income_slab",
                     color_discrete_sequence=[COLORS["navy"], COLORS["orange"], COLORS["red"],
                                              COLORS["green"], COLORS["purple"], "#e67e22"],
                     hole=0.45)
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    download_btn(pd.concat([itr22, itr23]), "itr_statistics_combined.csv")


# ════════════════════════════════════════════════════════════
# PAGE 5 — State-wise Analysis
# ════════════════════════════════════════════════════════════
elif page == "🗺 State-wise Analysis":
    st.title("🗺 State-wise PAN & Tax Analysis")
    pan = dfs.get("pan", pd.DataFrame())

    if pan.empty:
        st.error("Dataset not found.")
        st.stop()

    metric = st.selectbox(
        "Select Metric",
        ["total_pan", "male", "female", "individual", "company"]
    )

    st.markdown('<p class="section-header">State Ranking</p>', unsafe_allow_html=True)
    sorted_pan = pan.sort_values(metric, ascending=False)
    fig = px.bar(
        sorted_pan, x="state_ut", y=metric,
        color=metric, color_continuous_scale=["#d0e4f7", COLORS["navy"]],
        labels={"state_ut": "State / UT", metric: metric.replace("_", " ").title()},
    )
    fig.update_layout(template="plotly_white", xaxis_tickangle=-60, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    # Gender ratio heatmap
    st.markdown('<p class="section-header">Male-Female Ratio by State</p>', unsafe_allow_html=True)
    pan2 = pan.copy()
    pan2["female_pct"] = pan2["female"] / pan2["total_pan"] * 100
    fig = px.bar(
        pan2.sort_values("female_pct", ascending=False),
        x="state_ut", y="female_pct",
        color="female_pct", color_continuous_scale=["#fde8e8", COLORS["red"]],
        labels={"female_pct": "Female %", "state_ut": "State / UT"},
    )
    fig.update_layout(template="plotly_white", xaxis_tickangle=-60, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Full State-wise Data")
    st.dataframe(pan.sort_values("total_pan", ascending=False), use_container_width=True)
    download_btn(pan, "pan_statistics.csv")


# ════════════════════════════════════════════════════════════
# PAGE 6 — ML Forecasting
# ════════════════════════════════════════════════════════════
elif page == "🤖 ML Forecasting":
    st.title("🤖 Machine Learning Forecasting")
    st.markdown("Forecasts generated by **Linear Regression**, **Polynomial Regression**, and **Random Forest** — projected to **2040**.")

    if not forecasts:
        st.warning("Forecast CSVs not found. Run `python src/ml_models.py` to generate them.")
        st.stop()

    target_map = {
        "Net Tax Collection (₹ Crore)":   "net_tax_collection",
        "PAN Allotment (Units)":           "pan_allotment",
        "ITR Filing (Units)":              "itr_filing",
    }
    chosen = st.selectbox("Select Forecast Target", list(target_map.keys()))
    key = target_map[chosen]

    if key in forecasts:
        fc = forecasts[key]
        master = dfs.get("master", pd.DataFrame())

        model_choice = st.multiselect(
            "Models to display",
            ["Random Forest", "Linear Regression", "Polynomial"],
            default=["Random Forest", "Linear Regression", "Polynomial"],
        )

        fig = go.Figure()
        # Historical
        if not master.empty:
            hist_col = {"net_tax_collection": "net_tax_collection_cr",
                        "pan_allotment": "pan_allotted_cr",
                        "itr_filing": "itr_filed_cr"}.get(key)
            if hist_col and hist_col in master.columns:
                scale = 1e7 if key != "net_tax_collection" else 1
                fig.add_trace(go.Scatter(
                    x=master["financial_year"],
                    y=master[hist_col] * scale if key != "net_tax_collection" else master[hist_col],
                    name="Historical", line=dict(color=COLORS["navy"], width=3),
                    mode="lines+markers",
                ))

        model_col_map = {
            "Random Forest":      "rf_forecast",
            "Linear Regression":  "lr_forecast",
            "Polynomial":         "poly_forecast",
        }
        colors = [COLORS["orange"], COLORS["red"], COLORS["green"]]
        for i, (m_name, col) in enumerate(model_col_map.items()):
            if m_name in model_choice and col in fc.columns:
                fig.add_trace(go.Scatter(
                    x=fc["year"], y=fc[col],
                    name=m_name, line=dict(color=colors[i], width=2, dash="dash"),
                    mode="lines+markers",
                ))

        fig.update_layout(template="plotly_white", xaxis_tickangle=-45,
                          legend=dict(orientation="h", y=1.1),
                          yaxis_title=chosen, height=500)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Forecast Table")
        st.dataframe(fc, use_container_width=True)
        download_btn(fc, f"forecast_{key}.csv")

    # ML Metrics
    metrics_path = os.path.join(DATA, "ml_metrics.csv")
    if os.path.exists(metrics_path):
        st.markdown("---")
        st.subheader("📊 Model Performance Metrics")
        metrics_df = pd.read_csv(metrics_path)
        st.dataframe(
            metrics_df.style.format({"MAE": "{:,.0f}", "RMSE": "{:,.0f}", "R2": "{:.4f}"}),
            use_container_width=True,
        )
