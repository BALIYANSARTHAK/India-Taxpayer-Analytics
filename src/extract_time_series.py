"""
src/extract_time_series.py
--------------------------
Extracts the Time Series Data table from the official
Income Tax Department PDF.

Usage:
    python src/extract_time_series.py --pdf data/raw/time_series.pdf

If camelot fails (e.g. no PDF available), falls back to the
synthetic dataset produced by generate_data.py.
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
        print("camelot-py not installed. Run: pip install camelot-py[cv]")
        sys.exit(1)

    print(f"Reading PDF: {pdf_path}")
    tables = camelot.read_pdf(
        pdf_path,
        pages="all",
        flavor="lattice",          # try 'stream' if lattice fails
        suppress_stdout=True,
    )
    print(f"  Found {len(tables)} table(s)")

    frames = []
    for i, tbl in enumerate(tables):
        df = tbl.df
        # Drop completely empty rows / columns
        df = df.replace("", pd.NA).dropna(how="all").dropna(axis=1, how="all")
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    return combined


def clean_time_series(raw: pd.DataFrame) -> pd.DataFrame:
    """
    Renames columns, strips commas, converts numeric columns.
    Adjust column mapping to match your actual PDF layout.
    """
    raw.columns = raw.iloc[0]           # first row = header
    raw = raw[1:].reset_index(drop=True)

    col_map = {
        raw.columns[0]: "financial_year",
        raw.columns[1]: "gross_collection_cr",
        raw.columns[2]: "corporate_tax_cr",
        raw.columns[3]: "personal_income_tax_cr",
        raw.columns[4]: "refunds_cr",
        raw.columns[5]: "net_collection_cr",
    }
    raw.rename(columns=col_map, inplace=True)

    numeric_cols = [c for c in raw.columns if c != "financial_year"]
    for col in numeric_cols:
        raw[col] = (
            raw[col].astype(str)
            .str.replace(",", "", regex=False)
            .str.strip()
            .pipe(pd.to_numeric, errors="coerce")
        )

    raw.dropna(subset=["financial_year"], inplace=True)
    raw.drop_duplicates(subset=["financial_year"], inplace=True)
    return raw.reset_index(drop=True)


def load_fallback() -> pd.DataFrame:
    fallback = os.path.join(OUT_DIR, "direct_tax_collection.csv")
    if os.path.exists(fallback):
        print("  ⚠  Using synthetic fallback dataset.")
        return pd.read_csv(fallback)
    print("  ✗  Fallback not found. Run src/generate_data.py first.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Extract time series data from PDF")
    parser.add_argument("--pdf", default="", help="Path to source PDF")
    args = parser.parse_args()

    if args.pdf and os.path.exists(args.pdf):
        raw = extract_with_camelot(args.pdf)
        df = clean_time_series(raw)
    else:
        print("No PDF supplied / not found. Loading fallback data …")
        df = load_fallback()

    out = os.path.join(OUT_DIR, "direct_tax_collection.csv")
    df.to_csv(out, index=False)
    print(f"✓ Saved → {out}")
    print(df.head())


if __name__ == "__main__":
    main()
