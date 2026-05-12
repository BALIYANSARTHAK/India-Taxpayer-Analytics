"""
src/generate_data.py
--------------------
Generates realistic synthetic datasets modelled on official
Income Tax Department of India publications.
Run once to populate data/processed/ before any other script.
"""

import pandas as pd
import numpy as np
import os

SEED = 42
rng = np.random.default_rng(SEED)
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
os.makedirs(OUT, exist_ok=True)


# ─────────────────────────────────────────────────────────────
# 1. Direct Tax Collection  (2000-01 → 2024-25)
# ─────────────────────────────────────────────────────────────
def gen_direct_tax():
    years = [f"{y}-{str(y+1)[2:]}" for y in range(2000, 2025)]
    # Base figures approximate real ITD data (₹ crore)
    gross_collection = [
        68305, 82688, 101527, 105089, 132771, 165002,
        230181, 314330, 447933, 586941, 682664, 742273,
        741877, 838717, 1012726, 1142163, 1244786, 1306049,
        1498386, 1573855, 1841019, 1483263, 1714677, 1941836,
        2100000
    ]
    noise = rng.uniform(0.98, 1.02, len(years))
    gross = np.array(gross_collection) * noise
    corp_share = rng.uniform(0.58, 0.66, len(years))
    corp_tax = gross * corp_share
    personal_tax = gross * (1 - corp_share)
    refunds = gross * rng.uniform(0.10, 0.18, len(years))
    net_collection = gross - refunds
    gdp = np.array([
        57000000, 62000000, 70000000, 78000000, 88000000,
        99000000, 116000000, 133000000, 154000000, 171000000,
        178000000, 188000000, 200000000, 215000000, 236000000,
        257000000, 274000000, 295000000, 311000000, 340000000,
        360000000, 380000000, 400000000, 435000000, 460000000,
    ]) * rng.uniform(0.99, 1.01, len(years))
    tax_gdp = net_collection / gdp * 100

    df = pd.DataFrame({
        "financial_year": years,
        "gross_collection_cr": gross.round(0),
        "corporate_tax_cr": corp_tax.round(0),
        "personal_income_tax_cr": personal_tax.round(0),
        "refunds_cr": refunds.round(0),
        "net_collection_cr": net_collection.round(0),
        "gdp_cr": gdp.round(0),
        "tax_to_gdp_pct": tax_gdp.round(2),
    })
    path = os.path.join(OUT, "direct_tax_collection.csv")
    df.to_csv(path, index=False)
    print(f"✓ {path}")
    return df


# ─────────────────────────────────────────────────────────────
# 2. PAN Statistics
# ─────────────────────────────────────────────────────────────
STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
    "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
    "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra",
    "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman & Nicobar", "Chandigarh", "Dadra & Nagar Haveli",
    "Daman & Diu", "Delhi", "Lakshadweep", "Puducherry",
    "Jammu & Kashmir", "Ladakh",
]

PAN_BASE = {
    "Maharashtra": 3800, "Uttar Pradesh": 3200, "Gujarat": 2500,
    "Tamil Nadu": 2400, "Karnataka": 2200, "West Bengal": 2100,
    "Rajasthan": 1900, "Madhya Pradesh": 1700, "Delhi": 3500,
    "Andhra Pradesh": 1600, "Telangana": 1500, "Kerala": 1400,
    "Bihar": 1300, "Haryana": 1200, "Punjab": 1100,
}

def gen_pan_statistics():
    rows = []
    for state in STATES:
        base = PAN_BASE.get(state, rng.integers(150, 800))
        total = int(base * rng.uniform(0.95, 1.05)) * 1000
        male_pct = rng.uniform(0.60, 0.72)
        female_pct = rng.uniform(0.27, 0.38)
        other_pct = 1 - male_pct - female_pct
        male = int(total * male_pct)
        female = int(total * female_pct)
        other = total - male - female

        # Age brackets
        age_groups = ["Below 25", "25-35", "35-45", "45-55", "55-65", "Above 65"]
        age_weights = rng.dirichlet([2, 4, 3, 2.5, 1.5, 0.8])
        age_dist = (age_weights * total).astype(int)
        age_dist[-1] = total - age_dist[:-1].sum()

        # Entity types
        individual = int(total * rng.uniform(0.82, 0.90))
        huf = int(total * rng.uniform(0.02, 0.05))
        company = int(total * rng.uniform(0.04, 0.08))
        others_entity = total - individual - huf - company

        row = {
            "state_ut": state,
            "total_pan": total,
            "male": male,
            "female": female,
            "third_gender": other,
            "individual": individual,
            "huf": huf,
            "company": company,
            "other_entity": others_entity,
        }
        for ag, cnt in zip(age_groups, age_dist):
            row[f"age_{ag.lower().replace(' ', '_').replace('-', '_')}"] = int(cnt)
        rows.append(row)

    df = pd.DataFrame(rows)
    path = os.path.join(OUT, "pan_statistics.csv")
    df.to_csv(path, index=False)
    print(f"✓ {path}")
    return df


# ─────────────────────────────────────────────────────────────
# 3. ITR Statistics helper
# ─────────────────────────────────────────────────────────────
INCOME_SLABS = [
    "Below ₹2.5L", "₹2.5L-₹5L", "₹5L-₹10L",
    "₹10L-₹20L", "₹20L-₹50L", "Above ₹50L",
]

def gen_itr(ay_label: str, total_returns_lakh: float, seed_offset: int = 0):
    rng2 = np.random.default_rng(SEED + seed_offset)
    slabs = INCOME_SLABS
    slab_weights = rng2.dirichlet([3.5, 4.0, 3.0, 2.0, 1.0, 0.4])
    slab_counts = (slab_weights * total_returns_lakh * 1e5).astype(int)
    slab_counts[-1] = int(total_returns_lakh * 1e5) - slab_counts[:-1].sum()

    avg_income_map = {
        "Below ₹2.5L": 150000, "₹2.5L-₹5L": 350000,
        "₹5L-₹10L": 720000, "₹10L-₹20L": 1400000,
        "₹20L-₹50L": 3000000, "Above ₹50L": 12000000,
    }
    rows = []
    for slab, count in zip(slabs, slab_counts):
        avg_inc = avg_income_map[slab] * rng2.uniform(0.95, 1.05)
        avg_tax = avg_inc * rng2.uniform(0.05, 0.28)
        rows.append({
            "assessment_year": ay_label,
            "income_slab": slab,
            "number_of_returns": int(count),
            "avg_income_rs": int(avg_inc),
            "avg_tax_paid_rs": int(avg_tax),
            "total_income_cr": round(count * avg_inc / 1e7, 1),
            "total_tax_cr": round(count * avg_tax / 1e7, 1),
        })

    # ITR form breakdown
    form_types = ["ITR-1", "ITR-2", "ITR-3", "ITR-4", "ITR-5", "ITR-6", "ITR-7"]
    form_weights = rng2.dirichlet([5, 2, 1.5, 2.5, 0.5, 0.8, 0.2])
    form_counts = (form_weights * total_returns_lakh * 1e5).astype(int)
    form_counts[-1] = int(total_returns_lakh * 1e5) - form_counts[:-1].sum()
    form_df = pd.DataFrame({"assessment_year": ay_label, "itr_form": form_types, "count": form_counts})

    slab_df = pd.DataFrame(rows)
    return slab_df, form_df


def gen_itr_statistics():
    slab_22, form_22 = gen_itr("AY 2022-23", total_returns_lakh=694, seed_offset=10)
    slab_23, form_23 = gen_itr("AY 2023-24", total_returns_lakh=782, seed_offset=20)

    for df, name in [
        (pd.concat([slab_22, slab_23], ignore_index=True), "itr_statistics_slab.csv"),
        (pd.concat([form_22, form_23], ignore_index=True), "itr_statistics_form.csv"),
    ]:
        path = os.path.join(OUT, name)
        df.to_csv(path, index=False)
        print(f"✓ {path}")

    # Separate year CSVs
    for df, name in [(slab_22, "itr_statistics_2022.csv"), (slab_23, "itr_statistics_2023.csv")]:
        path = os.path.join(OUT, name)
        df.to_csv(path, index=False)
        print(f"✓ {path}")

    return slab_22, slab_23


# ─────────────────────────────────────────────────────────────
# 4. PAN Growth Time Series
# ─────────────────────────────────────────────────────────────
def gen_pan_growth():
    years = [f"{y}-{str(y+1)[2:]}" for y in range(2000, 2025)]
    pan_cumulative = np.array([
        4.2, 5.1, 6.0, 7.2, 8.5, 10.2, 12.1, 14.5, 17.0, 20.0,
        23.5, 27.2, 31.0, 35.5, 40.8, 46.5, 53.2, 61.0, 69.5, 79.0,
        91.8, 103.5, 113.2, 124.6, 135.0
    ]) * rng.uniform(0.98, 1.02, 25)  # crore
    yoy_growth = np.concatenate([[np.nan], np.diff(pan_cumulative) / pan_cumulative[:-1] * 100])
    df = pd.DataFrame({
        "financial_year": years,
        "pan_cumulative_cr": pan_cumulative.round(2),
        "yoy_growth_pct": np.round(yoy_growth, 2),
    })
    path = os.path.join(OUT, "pan_growth_timeseries.csv")
    df.to_csv(path, index=False)
    print(f"✓ {path}")
    return df


# ─────────────────────────────────────────────────────────────
# 5. Master taxpayer dataset
# ─────────────────────────────────────────────────────────────
def gen_master(tax_df, pan_df):
    years = [f"{y}-{str(y+1)[2:]}" for y in range(2000, 2025)]
    itr_filed = np.array([
        1.2, 1.5, 1.9, 2.2, 2.7, 3.0, 3.4, 4.0, 4.6, 5.2,
        5.9, 6.5, 7.1, 7.8, 8.5, 9.3, 10.0, 10.9, 11.8, 12.9,
        14.0, 15.6, 17.0, 18.9, 20.8
    ]) * rng.uniform(0.97, 1.03, 25)  # crore

    pan_data = np.array([
        4.2, 5.1, 6.0, 7.2, 8.5, 10.2, 12.1, 14.5, 17.0, 20.0,
        23.5, 27.2, 31.0, 35.5, 40.8, 46.5, 53.2, 61.0, 69.5, 79.0,
        91.8, 103.5, 113.2, 124.6, 135.0
    ]) * rng.uniform(0.98, 1.02, 25)

    master = pd.DataFrame({
        "financial_year": years,
        "net_tax_collection_cr": tax_df["net_collection_cr"].values,
        "gross_tax_collection_cr": tax_df["gross_collection_cr"].values,
        "corporate_tax_cr": tax_df["corporate_tax_cr"].values,
        "personal_tax_cr": tax_df["personal_income_tax_cr"].values,
        "pan_allotted_cr": pan_data.round(2),
        "itr_filed_cr": itr_filed.round(2),
        "tax_to_gdp_pct": tax_df["tax_to_gdp_pct"].values,
        "gdp_cr": tax_df["gdp_cr"].values,
    })
    path = os.path.join(OUT, "master_taxpayer_dataset.csv")
    master.to_csv(path, index=False)
    print(f"✓ {path}")
    return master


if __name__ == "__main__":
    print("Generating datasets …\n")
    tax_df = gen_direct_tax()
    pan_df = gen_pan_statistics()
    gen_itr_statistics()
    gen_pan_growth()
    gen_master(tax_df, pan_df)
    print("\n✅ All datasets generated in data/processed/")
