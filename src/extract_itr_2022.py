"""
src/extract_itr_2022.py  &  src/extract_itr_2023.py
-----------------------------------------------------
Template used for both assessment years.
Call with --ay 2022 or --ay 2023 to select the target year.

Usage:
    python src/extract_itr_2022.py --pdf data/raw/itr_stats_2022.pdf
    python src/extract_itr_2023.py --pdf data/raw/itr_stats_2023.pdf
"""

import argparse
import os
import sys
import pandas as pd

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


def extract_with_camelot(pdf_path: str) -> pd.DataFrame:
    try:
        import camelot
    except ImportError:
        print("camelot-py not installed.")
        sys.exit(1)
    tables = camelot.read_pdf(pdf_path, pages="all", flavor="lattice", suppress_stdout=True)
    frames = [t.df.replace("", pd.NA).dropna(how="all") for t in tables]
    return pd.concat(frames, ignore_index=True)


def clean_itr(raw: pd.DataFrame, ay: str) -> pd.DataFrame:
    raw.columns = raw.iloc[0]
    raw = raw[1:].reset_index(drop=True)

    col_map = {
        raw.columns[0]: "income_slab",
        raw.columns[1]: "number_of_returns",
        raw.columns[2]: "avg_income_rs",
        raw.columns[3]: "avg_tax_paid_rs",
        raw.columns[4]: "total_income_cr",
        raw.columns[5]: "total_tax_cr",
    }
    raw.rename(columns=col_map, inplace=True)
    raw.insert(0, "assessment_year", ay)

    numeric_cols = [c for c in raw.columns if c not in ("income_slab", "assessment_year")]
    for col in numeric_cols:
        raw[col] = (
            raw[col].astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .pipe(pd.to_numeric, errors="coerce")
        )
    raw.dropna(subset=["income_slab"], inplace=True)
    return raw.reset_index(drop=True)


def load_fallback(ay: str) -> pd.DataFrame:
    year_tag = "2022" if "2022" in ay else "2023"
    fallback = os.path.join(OUT_DIR, f"itr_statistics_{year_tag}.csv")
    if os.path.exists(fallback):
        print(f"  ⚠  Using synthetic fallback for {ay}.")
        return pd.read_csv(fallback)
    print(f"  ✗  Fallback not found for {ay}. Run src/generate_data.py first.")
    sys.exit(1)


def main(ay_label: str):
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default="")
    args = parser.parse_args()

    if args.pdf and os.path.exists(args.pdf):
        raw = extract_with_camelot(args.pdf)
        df = clean_itr(raw, ay_label)
    else:
        print("No PDF supplied. Loading fallback …")
        df = load_fallback(ay_label)

    tag = "2022" if "2022" in ay_label else "2023"
    out = os.path.join(OUT_DIR, f"itr_statistics_{tag}.csv")
    df.to_csv(out, index=False)
    print(f"✓ Saved → {out}")
    print(df.head())


if __name__ == "__main__":
    import sys
    # Detect which script is being called
    script_name = os.path.basename(sys.argv[0])
    ay = "AY 2022-23" if "2022" in script_name else "AY 2023-24"
    main(ay)
