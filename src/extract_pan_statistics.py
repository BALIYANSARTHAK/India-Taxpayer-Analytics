"""
src/extract_pan_statistics.py
------------------------------
Extracts PAN Allotment Statistics from the official PDF.

Usage:
    python src/extract_pan_statistics.py --pdf data/raw/pan_statistics.pdf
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


def clean_pan(raw: pd.DataFrame) -> pd.DataFrame:
    raw.columns = raw.iloc[0]
    raw = raw[1:].reset_index(drop=True)

    col_map = {
        raw.columns[0]: "state_ut",
        raw.columns[1]: "total_pan",
        raw.columns[2]: "male",
        raw.columns[3]: "female",
        raw.columns[4]: "individual",
        raw.columns[5]: "company",
    }
    raw.rename(columns=col_map, inplace=True)

    numeric_cols = [c for c in raw.columns if c != "state_ut"]
    for col in numeric_cols:
        raw[col] = (
            raw[col].astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .pipe(pd.to_numeric, errors="coerce")
        )

    raw.dropna(subset=["state_ut"], inplace=True)
    raw = raw[raw["state_ut"].str.strip() != ""]
    return raw.reset_index(drop=True)


def load_fallback() -> pd.DataFrame:
    fallback = os.path.join(OUT_DIR, "pan_statistics.csv")
    if os.path.exists(fallback):
        print("  ⚠  Using synthetic fallback dataset.")
        return pd.read_csv(fallback)
    print("  ✗  Fallback not found. Run src/generate_data.py first.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default="")
    args = parser.parse_args()

    if args.pdf and os.path.exists(args.pdf):
        raw = extract_with_camelot(args.pdf)
        df = clean_pan(raw)
    else:
        print("No PDF supplied. Loading fallback …")
        df = load_fallback()

    out = os.path.join(OUT_DIR, "pan_statistics.csv")
    df.to_csv(out, index=False)
    print(f"✓ Saved → {out}")
    print(df.head())


if __name__ == "__main__":
    main()
