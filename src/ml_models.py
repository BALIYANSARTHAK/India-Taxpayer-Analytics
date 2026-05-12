"""
src/ml_models.py
----------------
Trains forecasting models for:
  1. Net Direct Tax Collection
  2. PAN Allotment
  3. ITR Filing

Models: Linear Regression, Polynomial Regression, Random Forest
Evaluates: MAE, RMSE, R²
Saves: trained models (.joblib) + forecast CSVs + plots
"""

import os
import warnings
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.linear_model    import LinearRegression
from sklearn.ensemble        import RandomForestRegressor
from sklearn.preprocessing   import PolynomialFeatures
from sklearn.pipeline        import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics         import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")

DATA    = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
VIS     = os.path.join(os.path.dirname(__file__), "..", "visuals")
MODELS  = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(VIS,    exist_ok=True)
os.makedirs(MODELS, exist_ok=True)

NAVY   = "#1a3a5c"
ORANGE = "#f5a623"
RED    = "#e84545"
BG     = "#f8f9fa"


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def evaluate(name: str, y_true, y_pred) -> dict:
    mae  = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2   = r2_score(y_true, y_pred)
    print(f"  {name:30s}  MAE={mae:,.0f}  RMSE={rmse:,.0f}  R²={r2:.4f}")
    return {"model": name, "MAE": mae, "RMSE": rmse, "R2": r2}


def plot_forecast(title: str, years_hist, y_hist,
                  years_fut, y_fut_rf, y_fut_lr, y_fut_poly,
                  ylabel: str, fname: str):
    fig, ax = plt.subplots(figsize=(13, 5), facecolor=BG)
    ax.set_facecolor(BG)
    ax.plot(years_hist, y_hist,    color=NAVY,   lw=2.5, label="Historical",    marker="o", ms=4)
    ax.plot(years_fut,  y_fut_rf,  color=ORANGE, lw=2,   label="Random Forest", ls="--",    marker="s", ms=4)
    ax.plot(years_fut,  y_fut_lr,  color=RED,    lw=2,   label="Linear Reg",    ls=":",     marker="^", ms=4)
    ax.plot(years_fut,  y_fut_poly,color="#2ecc71",lw=2, label="Polynomial",    ls="-.",    marker="D", ms=4)
    ax.axvline(x=years_hist[-1], color="grey", lw=1, ls="--", alpha=0.7)
    ax.set_title(title, fontsize=14, fontweight="bold", color=NAVY)
    ax.set_ylabel(ylabel)
    ax.legend()
    plt.tight_layout()
    path = os.path.join(VIS, fname)
    plt.savefig(path, bbox_inches="tight", facecolor=BG)
    plt.close()
    print(f"  ✓ {fname}")


def plot_actual_vs_predicted(title: str, y_true, y_pred_rf, y_pred_lr, fname: str):
    fig, ax = plt.subplots(figsize=(8, 6), facecolor=BG)
    ax.set_facecolor(BG)
    ax.scatter(y_true, y_pred_rf, color=ORANGE, alpha=0.7, label="Random Forest", edgecolors="white", lw=0.5, s=60)
    ax.scatter(y_true, y_pred_lr, color=NAVY,   alpha=0.7, label="Linear Reg",    edgecolors="white", lw=0.5, s=60, marker="^")
    mn, mx = min(y_true.min(), y_pred_rf.min()), max(y_true.max(), y_pred_rf.max())
    ax.plot([mn, mx], [mn, mx], "k--", lw=1, label="Perfect fit")
    ax.set_xlabel("Actual")
    ax.set_ylabel("Predicted")
    ax.set_title(title, fontsize=13, fontweight="bold", color=NAVY)
    ax.legend()
    plt.tight_layout()
    path = os.path.join(VIS, fname)
    plt.savefig(path, bbox_inches="tight", facecolor=BG)
    plt.close()
    print(f"  ✓ {fname}")


# ─────────────────────────────────────────────────────────────
# Core training function
# ─────────────────────────────────────────────────────────────
def train_and_forecast(X, y, target_name: str, future_years: list,
                       ylabel: str, hist_years: list) -> pd.DataFrame:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Linear Regression
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    lr_pred = lr.predict(X_test)

    # Polynomial Regression (degree 2)
    poly_pipe = Pipeline([
        ("poly", PolynomialFeatures(degree=2, include_bias=False)),
        ("lr",   LinearRegression()),
    ])
    poly_pipe.fit(X_train, y_train)
    poly_pred = poly_pipe.predict(X_test)

    # Random Forest
    rf = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)

    print(f"\n── {target_name} ──")
    metrics = [
        evaluate("Linear Regression", y_test, lr_pred),
        evaluate("Polynomial Regression", y_test, poly_pred),
        evaluate("Random Forest", y_test, rf_pred),
    ]

    # Save models
    joblib.dump(lr,        os.path.join(MODELS, f"{target_name}_lr.joblib"))
    joblib.dump(poly_pipe, os.path.join(MODELS, f"{target_name}_poly.joblib"))
    joblib.dump(rf,        os.path.join(MODELS, f"{target_name}_rf.joblib"))

    # Actual vs Predicted plot (on test set)
    plot_actual_vs_predicted(
        f"{target_name} — Actual vs Predicted (Test Set)",
        y_test, rf_pred, lr_pred,
        f"ml_{target_name.lower().replace(' ', '_')}_avp.png"
    )

    # Future forecast
    X_fut = np.array(future_years).reshape(-1, 1)
    fut_rf   = rf.predict(X_fut)
    fut_lr   = lr.predict(X_fut)
    fut_poly = poly_pipe.predict(X_fut)

    # Forecast plot
    fut_labels = [f"{y}-{str(y+1)[2:]}" for y in future_years]
    plot_forecast(
        f"{target_name} — Forecast to {future_years[-1]}",
        hist_years, y,
        fut_labels, fut_rf, fut_lr, fut_poly,
        ylabel,
        f"ml_{target_name.lower().replace(' ', '_')}_forecast.png"
    )

    forecast_df = pd.DataFrame({
        "year": fut_labels,
        "rf_forecast": fut_rf,
        "lr_forecast": fut_lr,
        "poly_forecast": fut_poly,
    })
    out = os.path.join(DATA, f"forecast_{target_name.lower().replace(' ', '_')}.csv")
    forecast_df.to_csv(out, index=False)
    print(f"  ✓ Forecast saved → {out}")

    return pd.DataFrame(metrics)


# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────
def run_ml():
    master = pd.read_csv(os.path.join(DATA, "master_taxpayer_dataset.csv"))

    # Encode year as integer index
    master["year_idx"] = np.arange(1, len(master) + 1)
    X = master[["year_idx"]].values

    FORECAST_YEARS = list(range(2025, 2041))   # up to 2040

    all_metrics = []

    # 1. Net Tax Collection
    y = master["net_tax_collection_cr"].values
    m = train_and_forecast(
        X, y, "Net Tax Collection",
        FORECAST_YEARS, "₹ Crore",
        master["financial_year"].tolist()
    )
    all_metrics.append(m)

    # 2. PAN Allotment
    y = master["pan_allotted_cr"].values * 1e7  # convert crore back to units
    m = train_and_forecast(
        X, y, "PAN Allotment",
        FORECAST_YEARS, "Total PAN (Crore units)",
        master["financial_year"].tolist()
    )
    all_metrics.append(m)

    # 3. ITR Filing
    y = master["itr_filed_cr"].values * 1e7
    m = train_and_forecast(
        X, y, "ITR Filing",
        FORECAST_YEARS, "Returns Filed (Crore units)",
        master["financial_year"].tolist()
    )
    all_metrics.append(m)

    # Save consolidated metrics
    metrics_df = pd.concat(all_metrics, ignore_index=True)
    out = os.path.join(DATA, "ml_metrics.csv")
    metrics_df.to_csv(out, index=False)
    print(f"\n✅ All ML tasks complete. Metrics → {out}")
    return metrics_df


if __name__ == "__main__":
    run_ml()
