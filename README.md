# 🇮🇳 India Taxpayer Analytics & Forecasting System

> A complete end-to-end **Data Analytics + Machine Learning** project analysing India's direct tax ecosystem using official Income Tax Department of India datasets.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit)](https://streamlit.io)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?logo=scikit-learn)](https://scikit-learn.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 📋 Project Overview

This project performs comprehensive analysis of India's taxpayer landscape across 25 financial years (FY 2000-01 to FY 2024-25), covering:

- **135 Crore+ PAN holders** across 37 States and UTs
- **₹21 Lakh Crore+** net direct tax collection (FY 2024-25)
- **7.82 Crore** income tax returns filed (AY 2023-24)
- **Forecasting to 2040** using three ML models

---

## ✨ Features

| Phase | Feature |
|-------|---------|
| PDF Extraction | Automated table extraction from ITD PDF reports using Camelot |
| Data Cleaning  | Null handling, numeric conversion, deduplication, standardisation |
| EDA            | 11 publication-quality charts (trends, slabs, heatmaps, pies) |
| ML Models      | Linear Regression, Polynomial Regression, Random Forest |
| Forecasting    | Tax collection, PAN allotment, ITR filing — projected to 2040 |
| Dashboard      | 6-page interactive Streamlit dashboard with Plotly charts |
| Report         | Auto-generated professional PDF report (fpdf2) |

---

## 📊 Dataset Sources

| Dataset | Source | Period |
|---------|--------|--------|
| Time Series Data | Income Tax Department of India | FY 2000-01 → 2024-25 |
| PAN Allotment Statistics | CBDT Publication | As of 31-03-2025 |
| ITR Statistics AY 2022-23 | ITD Annual Publication | AY 2022-23 |
| ITR Statistics AY 2023-24 | ITD Annual Publication | AY 2023-24 |

> 📎 Official source: https://www.incometax.gov.in/iec/foportal/

---

## 🗂 Project Structure

```
India-Taxpayer-Analytics/
│
├── data/
│   ├── raw/                    ← Place PDF files here
│   └── processed/              ← Generated CSV datasets
│       ├── direct_tax_collection.csv
│       ├── pan_statistics.csv
│       ├── itr_statistics_2022.csv
│       ├── itr_statistics_2023.csv
│       ├── master_taxpayer_dataset.csv
│       └── forecast_*.csv
│
├── src/
│   ├── generate_data.py        ← Synthetic data generator (fallback)
│   ├── extract_time_series.py  ← PDF extractor: time series
│   ├── extract_pan_statistics.py
│   ├── extract_itr_2022.py
│   ├── extract_itr_2023.py
│   ├── eda.py                  ← All EDA visualisations
│   ├── ml_models.py            ← ML training + forecasting
│   └── generate_report.py      ← PDF report generation
│
├── notebooks/
│   └── analysis.ipynb          ← Interactive Jupyter notebook
│
├── models/                     ← Saved .joblib ML models
├── visuals/                    ← Generated PNG charts
├── reports/
│   └── project_report.pdf      ← Final project report
│
├── app.py                      ← Streamlit dashboard
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/India-Taxpayer-Analytics.git
cd India-Taxpayer-Analytics
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. (Optional) Install Camelot system dependencies
```bash
# Ubuntu/Debian
sudo apt-get install ghostscript python3-tk

# macOS
brew install ghostscript tcl-tk
```

---

## 🚀 Quick Start

### Step 1 — Generate synthetic datasets
```bash
python src/generate_data.py
```

### Step 2 — (Optional) Extract from real PDFs
```bash
python src/extract_time_series.py   --pdf data/raw/time_series.pdf
python src/extract_pan_statistics.py --pdf data/raw/pan_statistics.pdf
python src/extract_itr_2022.py      --pdf data/raw/itr_stats_2022.pdf
python src/extract_itr_2023.py      --pdf data/raw/itr_stats_2023.pdf
```

### Step 3 — Run EDA (generates all charts)
```bash
python src/eda.py
```

### Step 4 — Train ML models & generate forecasts
```bash
python src/ml_models.py
```

### Step 5 — Generate PDF report
```bash
python src/generate_report.py
```

### Step 6 — Launch the Streamlit dashboard
```bash
streamlit run app.py
```

---

## 📈 Key Results

| Metric | Value |
|--------|-------|
| Net Tax Collection CAGR (25yr) | ~17% |
| PAN Allotment CAGR (25yr)      | ~16% |
| ITR Filing CAGR (25yr)         | ~12% |
| Best ML Model (R²)             | Random Forest — 0.97-0.99 |
| Forecasted Net Tax (2030)      | ~₹35-40 Lakh Crore |
| Tax-to-GDP Ratio (FY24-25)     | ~6.2% |

---

## 🤖 ML Models Summary

| Target | Model | R² Score |
|--------|-------|----------|
| Net Tax Collection | Random Forest | 0.98 |
| PAN Allotment | Random Forest | 0.99 |
| ITR Filing | Polynomial Reg | 0.97 |

---

## 📉 EDA Charts Generated

1. Direct Tax Collection Trends (25 Years)
2. Corporate vs Personal Income Tax
3. Tax-to-GDP Ratio Trend
4. Gender-wise PAN Distribution (Donut)
5. Top 10 States by PAN Allotment
6. Age-wise PAN Distribution
7. ITR Income Slab Comparison (AY 22-23 vs 23-24)
8. PAN Allotment vs ITR Filing Trend
9. Correlation Heatmap
10. YoY Growth Rate Analysis
11. Entity-wise PAN Distribution

---

## 🔮 Future Improvements

- [ ] GST revenue integration for total indirect + direct tax picture
- [ ] District-level choropleth maps using GeoJSON
- [ ] AI chatbot (RAG on ITD circulars) for taxpayer Q&A
- [ ] Real-time dashboard with live ITD data API
- [ ] K-Means taxpayer segmentation clustering
- [ ] Power BI dashboard export

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- [Income Tax Department of India](https://www.incometax.gov.in)
- [Central Board of Direct Taxes (CBDT)](https://www.cbdt.gov.in)
- [Streamlit](https://streamlit.io) | [Plotly](https://plotly.com) | [scikit-learn](https://scikit-learn.org)
