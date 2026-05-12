"""
src/eda.py
----------
Performs comprehensive Exploratory Data Analysis on all datasets
and saves figures to visuals/.
"""

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

warnings.filterwarnings("ignore")

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
VIS  = os.path.join(os.path.dirname(__file__), "..", "visuals")
os.makedirs(VIS, exist_ok=True)

# ── Colour palette ──────────────────────────────────────────
PALETTE   = ["#1a3a5c", "#e84545", "#f5a623", "#2ecc71", "#9b59b6", "#16a085"]
ORANGE    = "#f5a623"
NAVY      = "#1a3a5c"
RED       = "#e84545"
BG        = "#f8f9fa"

sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 130,
})

def savefig(name: str):
    path = os.path.join(VIS, name)
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight", facecolor=BG)
    plt.close()
    print(f"  ✓ {name}")


# ════════════════════════════════════════════════════════════
# 1. Direct Tax Collection Trends
# ════════════════════════════════════════════════════════════
def plot_tax_trends(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(13, 5), facecolor=BG)
    ax.set_facecolor(BG)
    x = range(len(df))
    ax.fill_between(x, df["net_collection_cr"] / 1e5, alpha=0.15, color=NAVY)
    ax.plot(x, df["net_collection_cr"] / 1e5, color=NAVY, lw=2.5, label="Net Collection")
    ax.plot(x, df["gross_collection_cr"] / 1e5, color=ORANGE, lw=2, ls="--", label="Gross Collection")
    ax.set_xticks(list(x)[::3])
    ax.set_xticklabels(df["financial_year"].iloc[::3], rotation=45, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"₹{v:.0f}L Cr"))
    ax.set_title("Direct Tax Collection Trends (2000-01 to 2024-25)", fontsize=14, fontweight="bold", color=NAVY)
    ax.set_ylabel("Collection (Lakh Crore ₹)")
    ax.legend()
    savefig("01_tax_collection_trends.png")


# ════════════════════════════════════════════════════════════
# 2. Corporate vs Personal Tax
# ════════════════════════════════════════════════════════════
def plot_corp_vs_personal(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(13, 5), facecolor=BG)
    ax.set_facecolor(BG)
    x = np.arange(len(df))
    w = 0.4
    ax.bar(x - w/2, df["corporate_tax_cr"] / 1e5, w, label="Corporate Tax", color=NAVY)
    ax.bar(x + w/2, df["personal_income_tax_cr"] / 1e5, w, label="Personal Income Tax", color=RED)
    ax.set_xticks(x[::3])
    ax.set_xticklabels(df["financial_year"].iloc[::3], rotation=45, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"₹{v:.0f}L Cr"))
    ax.set_title("Corporate Tax vs Personal Income Tax", fontsize=14, fontweight="bold", color=NAVY)
    ax.legend()
    savefig("02_corporate_vs_personal.png")


# ════════════════════════════════════════════════════════════
# 3. Tax-to-GDP Ratio
# ════════════════════════════════════════════════════════════
def plot_tax_gdp(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(12, 4), facecolor=BG)
    ax.set_facecolor(BG)
    ax.plot(df["financial_year"], df["tax_to_gdp_pct"], color=ORANGE, lw=2.5, marker="o", ms=4)
    ax.fill_between(range(len(df)), df["tax_to_gdp_pct"], alpha=0.2, color=ORANGE)
    ax.set_xticklabels(df["financial_year"], rotation=45, ha="right", fontsize=7)
    ax.set_xticks(range(0, len(df), 3))
    ax.set_xticklabels(df["financial_year"].iloc[::3], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Tax / GDP (%)")
    ax.set_title("Direct Tax to GDP Ratio", fontsize=14, fontweight="bold", color=NAVY)
    savefig("03_tax_to_gdp.png")


# ════════════════════════════════════════════════════════════
# 4. PAN Gender Distribution (pie)
# ════════════════════════════════════════════════════════════
def plot_gender_pie(pan: pd.DataFrame):
    total_male   = pan["male"].sum()
    total_female = pan["female"].sum()
    total_other  = pan["third_gender"].sum()
    sizes  = [total_male, total_female, total_other]
    labels = ["Male", "Female", "Third Gender"]
    colors = [NAVY, RED, ORANGE]
    fig, ax = plt.subplots(figsize=(7, 7), facecolor=BG)
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, colors=colors,
        autopct="%1.1f%%", startangle=140,
        pctdistance=0.82, wedgeprops=dict(width=0.55)
    )
    for at in autotexts:
        at.set_fontsize(11)
        at.set_fontweight("bold")
    ax.set_title("Gender-wise PAN Distribution (All India)", fontsize=14, fontweight="bold", color=NAVY)
    savefig("04_gender_pan_distribution.png")


# ════════════════════════════════════════════════════════════
# 5. Top 10 States by PAN Count
# ════════════════════════════════════════════════════════════
def plot_top_states_pan(pan: pd.DataFrame):
    top = pan.nlargest(10, "total_pan")
    fig, ax = plt.subplots(figsize=(11, 5), facecolor=BG)
    ax.set_facecolor(BG)
    bars = ax.barh(top["state_ut"], top["total_pan"] / 1e7, color=PALETTE[:10])
    ax.bar_label(bars, fmt="%.1f Cr", padding=4, fontsize=8)
    ax.set_xlabel("PAN Allotted (Crore)")
    ax.set_title("Top 10 States / UTs by PAN Allotment", fontsize=14, fontweight="bold", color=NAVY)
    ax.invert_yaxis()
    savefig("05_top_states_pan.png")


# ════════════════════════════════════════════════════════════
# 6. Age-wise PAN Distribution
# ════════════════════════════════════════════════════════════
def plot_age_distribution(pan: pd.DataFrame):
    age_cols = [c for c in pan.columns if c.startswith("age_")]
    age_totals = pan[age_cols].sum()
    labels = [c.replace("age_", "").replace("_", " ").title() for c in age_cols]
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=BG)
    ax.set_facecolor(BG)
    bars = ax.bar(labels, age_totals / 1e7, color=PALETTE)
    ax.bar_label(bars, fmt="%.1f Cr", padding=3, fontsize=8)
    ax.set_ylabel("PAN Holders (Crore)")
    ax.set_title("Age-wise PAN Distribution (All India)", fontsize=14, fontweight="bold", color=NAVY)
    savefig("06_age_pan_distribution.png")


# ════════════════════════════════════════════════════════════
# 7. ITR Income Slab Analysis
# ════════════════════════════════════════════════════════════
def plot_income_slabs(itr22: pd.DataFrame, itr23: pd.DataFrame):
    slabs = itr22["income_slab"].values
    x = np.arange(len(slabs))
    w = 0.35
    fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
    ax.set_facecolor(BG)
    ax.bar(x - w/2, itr22["number_of_returns"] / 1e7, w, label="AY 2022-23", color=NAVY)
    ax.bar(x + w/2, itr23["number_of_returns"] / 1e7, w, label="AY 2023-24", color=ORANGE)
    ax.set_xticks(x)
    ax.set_xticklabels(slabs, rotation=25, ha="right", fontsize=9)
    ax.set_ylabel("Returns Filed (Crore)")
    ax.set_title("Income Slab-wise ITR Filing Comparison", fontsize=14, fontweight="bold", color=NAVY)
    ax.legend()
    savefig("07_income_slab_itr.png")


# ════════════════════════════════════════════════════════════
# 8. Return Filing Trends
# ════════════════════════════════════════════════════════════
def plot_return_trends(master: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
    ax.set_facecolor(BG)
    ax.plot(master["financial_year"], master["itr_filed_cr"], color=RED, lw=2.5, marker="o", ms=4, label="ITR Filed")
    ax.plot(master["financial_year"], master["pan_allotted_cr"], color=NAVY, lw=2.5, ls="--", marker="s", ms=4, label="PAN Allotted")
    ax.set_xticks(range(0, len(master), 3))
    ax.set_xticklabels(master["financial_year"].iloc[::3], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Crore")
    ax.set_title("PAN Allotment vs ITR Filing Trend", fontsize=14, fontweight="bold", color=NAVY)
    ax.legend()
    savefig("08_pan_vs_itr_trend.png")


# ════════════════════════════════════════════════════════════
# 9. Correlation Heatmap
# ════════════════════════════════════════════════════════════
def plot_correlation(master: pd.DataFrame):
    num = master.select_dtypes(include=np.number)
    corr = num.corr()
    fig, ax = plt.subplots(figsize=(10, 8), facecolor=BG)
    sns.heatmap(
        corr, annot=True, fmt=".2f", cmap="RdYlGn",
        linewidths=0.4, ax=ax, square=True,
        annot_kws={"size": 8}
    )
    ax.set_title("Correlation Heatmap — Master Dataset", fontsize=14, fontweight="bold", color=NAVY)
    savefig("09_correlation_heatmap.png")


# ════════════════════════════════════════════════════════════
# 10. Taxpayer Growth Rate (YoY)
# ════════════════════════════════════════════════════════════
def plot_growth_rate(master: pd.DataFrame):
    master = master.copy()
    master["itr_growth_pct"] = master["itr_filed_cr"].pct_change() * 100
    master["pan_growth_pct"] = master["pan_allotted_cr"].pct_change() * 100
    fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
    ax.set_facecolor(BG)
    ax.bar(master.index, master["itr_growth_pct"], color=ORANGE, alpha=0.8, label="ITR YoY Growth %")
    ax.plot(master.index, master["pan_growth_pct"], color=NAVY, lw=2, marker="D", ms=4, label="PAN YoY Growth %")
    ax.axhline(0, color="grey", lw=0.8, ls="--")
    ax.set_xticks(master.index[::3])
    ax.set_xticklabels(master["financial_year"].iloc[::3], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Growth (%)")
    ax.set_title("YoY Taxpayer Growth Rate", fontsize=14, fontweight="bold", color=NAVY)
    ax.legend()
    savefig("10_growth_rate.png")


# ════════════════════════════════════════════════════════════
# 11. Entity-wise PAN pie
# ════════════════════════════════════════════════════════════
def plot_entity_pie(pan: pd.DataFrame):
    entity_cols = ["individual", "huf", "company", "other_entity"]
    totals = [pan[c].sum() for c in entity_cols]
    labels = ["Individual", "HUF", "Company", "Others"]
    colors = [NAVY, ORANGE, RED, "#2ecc71"]
    fig, ax = plt.subplots(figsize=(7, 7), facecolor=BG)
    ax.pie(totals, labels=labels, colors=colors, autopct="%1.1f%%",
           startangle=90, wedgeprops=dict(width=0.6))
    ax.set_title("Entity-wise PAN Distribution", fontsize=14, fontweight="bold", color=NAVY)
    savefig("11_entity_pan_pie.png")


# ════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════
def run_eda():
    tax    = pd.read_csv(os.path.join(DATA, "direct_tax_collection.csv"))
    pan    = pd.read_csv(os.path.join(DATA, "pan_statistics.csv"))
    itr22  = pd.read_csv(os.path.join(DATA, "itr_statistics_2022.csv"))
    itr23  = pd.read_csv(os.path.join(DATA, "itr_statistics_2023.csv"))
    master = pd.read_csv(os.path.join(DATA, "master_taxpayer_dataset.csv"))

    print("Running EDA …")
    plot_tax_trends(tax)
    plot_corp_vs_personal(tax)
    plot_tax_gdp(tax)
    plot_gender_pie(pan)
    plot_top_states_pan(pan)
    plot_age_distribution(pan)
    plot_income_slabs(itr22, itr23)
    plot_return_trends(master)
    plot_correlation(master)
    plot_growth_rate(master)
    plot_entity_pie(pan)
    print(f"\n✅ All visuals saved to {VIS}")


if __name__ == "__main__":
    run_eda()
