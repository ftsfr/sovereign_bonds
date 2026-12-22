"""
Fetches JP Morgan EMBI (Emerging Markets Bond Index) data from Bloomberg.

This module pulls JP Morgan index levels for emerging market bonds in US dollars.
The README lists which tickers a public source confirms.
"""

import sys
from pathlib import Path

sys.path.insert(0, "./src")

import pandas as pd

import chartbook

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"
END_DATE = pd.Timestamp.today().strftime("%Y-%m-%d")

# JP Morgan total return index tickers
TOTAL_RETURN_TICKERS = [
    "JPEIGLBL Index",   # EMBI Global
    "JPEIDIVR Index",   # EMBI Global Diversified
    "JPMCEMBI Index",   # CEMBI (corporate bonds)
]

# Individual country EMBI indices (selected major EM countries)
COUNTRY_TICKERS = [
    "JPEIBRAZ Index",   # Brazil
    "JPEIMEX Index",    # Mexico
    "JPEIRUSS Index",   # Russia
    "JPEITKEY Index",   # Turkey
    "JPEISAFR Index",   # South Africa
    "JPEIINDN Index",   # Indonesia
    "JPEICOLO Index",   # Colombia
    "JPEICHIN Index",   # China
]


def find_missing_tickers(df, tickers, field="PX_LAST"):
    """Return the requested tickers that have no column, or no value, in the pulled data."""
    return [
        t for t in tickers
        if f"{t}_{field}" not in df.columns or df[f"{t}_{field}"].isna().all()
    ]


def pull_embi_data(start_date="1994-01-01", end_date=END_DATE):
    """
    Fetch historical JP Morgan EMBI data from Bloomberg using xbbg.

    Parameters
    ----------
    start_date : str
        Start date in 'YYYY-MM-DD' format
    end_date : str
        End date in 'YYYY-MM-DD' format

    Returns
    -------
    dict
        Dictionary with DataFrames:
        - 'embi_total_return': Total return index levels
        - 'embi_country': Country index levels

    Raises
    ------
    ValueError
        If Bloomberg returns no data for a requested ticker. xbbg leaves such a ticker
        out without a message.
    """
    # import here to enhance compatibility with devices that don't support xbbg
    from xbbg import blp

    fields = ["PX_LAST"]

    # Helper to flatten multi-index columns from xbbg
    def process_bloomberg_df(df):
        if not df.empty and isinstance(df.columns, pd.MultiIndex):
            df.columns = [f"{t[0]}_{t[1]}" for t in df.columns]
            df.reset_index(inplace=True)
        return df

    print(">> Pulling JP Morgan EMBI data from Bloomberg...")

    # Pull total return indices
    print("   Pulling EMBI total return indices...")
    total_return_df = process_bloomberg_df(
        blp.bdh(
            tickers=TOTAL_RETURN_TICKERS,
            flds=fields,
            start_date=start_date,
            end_date=end_date,
        )
    )

    # Pull country indices
    print("   Pulling country EMBI indices...")
    country_df = process_bloomberg_df(
        blp.bdh(
            tickers=COUNTRY_TICKERS,
            flds=fields,
            start_date=start_date,
            end_date=end_date,
        )
    )

    missing = (
        find_missing_tickers(total_return_df, TOTAL_RETURN_TICKERS)
        + find_missing_tickers(country_df, COUNTRY_TICKERS)
    )
    if missing:
        raise ValueError(
            f"Bloomberg returned no data for: {', '.join(missing)}. Nothing was saved. "
            "Check these tickers on the terminal (see the ticker list in the README)."
        )

    return {
        "embi_total_return": total_return_df,
        "embi_country": country_df,
    }


def load_embi_total_return(data_dir=DATA_DIR):
    """Load EMBI total return indices from parquet file."""
    path = data_dir / "embi_total_return.parquet"
    return pd.read_parquet(path)


def load_embi_country(data_dir=DATA_DIR):
    """Load country EMBI indices from parquet file."""
    path = data_dir / "embi_country.parquet"
    return pd.read_parquet(path)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Pull data from source
    data = pull_embi_data()

    # Save each dataset to parquet
    data["embi_total_return"].to_parquet(DATA_DIR / "embi_total_return.parquet")
    print(f">> Saved embi_total_return.parquet")

    data["embi_country"].to_parquet(DATA_DIR / "embi_country.parquet")
    print(f">> Saved embi_country.parquet")


if __name__ == "__main__":
    main()
