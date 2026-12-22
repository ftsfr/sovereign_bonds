"""
Calculate returns from JP Morgan EMBI indices.

This module computes returns, as decimals, from the index levels. Each return runs from
one quote of a series to its next quote, so nothing is filled.

Data Sources:
    - Bloomberg JP Morgan EMBI indices
"""

import sys
from pathlib import Path

sys.path.insert(0, "./src")

import pandas as pd

import chartbook
import pull_bbg_embi

BASE_DIR = chartbook.env.get_project_root()
DATA_DIR = BASE_DIR / "_data"

# Mapping from Bloomberg tickers to friendly names
TOTAL_RETURN_MAPPING = {
    "JPEIGLBL": "EMBI_Global",
    "JPEIDIVR": "EMBI_Global_Diversified",
    "JPMCEMBI": "CEMBI_Corporate",
}

COUNTRY_MAPPING = {
    "JPEIBRAZ": "EMBI_Brazil",
    "JPEIMEX": "EMBI_Mexico",
    "JPEIRUSS": "EMBI_Russia",
    "JPEITKEY": "EMBI_Turkey",
    "JPEISAFR": "EMBI_South_Africa",
    "JPEIINDN": "EMBI_Indonesia",
    "JPEICOLO": "EMBI_Colombia",
    "JPEICHIN": "EMBI_China",
}


def prepare_data(df, mapping):
    """
    Prepare Bloomberg data by cleaning column names.

    Parameters
    ----------
    df : pd.DataFrame
        Raw data from Bloomberg
    mapping : dict
        Mapping from ticker codes to friendly names

    Returns
    -------
    pd.DataFrame
        DataFrame with cleaned column names

    Raises
    ------
    ValueError
        If a ticker in the mapping has no column or no data
    """
    # Set Date as index
    df = df.set_index("index") if "index" in df.columns else df

    # Clean up column names
    new_cols = {}
    for col in df.columns:
        if "_PX_LAST" in col:
            ticker = col.split()[0]
            if ticker in mapping:
                new_cols[col] = mapping[ticker]
    df = df.rename(columns=new_cols)

    missing = [
        ticker for ticker, name in mapping.items()
        if name not in df.columns or df[name].isna().all()
    ]
    if missing:
        raise ValueError(f"No data in the pulled files for: {', '.join(missing)}")

    return df


def compute_returns(index_df):
    """
    Compute returns from index levels, each series on its own observed days.

    A series has no return on a day without a quote. The first quote after a gap gives the
    return since the last quote, over more than one day. Nothing follows the last quote.

    Parameters
    ----------
    index_df : pd.DataFrame
        DataFrame with total return index levels

    Returns
    -------
    pd.DataFrame
        DataFrame with returns (decimal, 0.01 is 1%)
    """
    returns_df = pd.DataFrame(
        {
            col: index_df[col].dropna().pct_change(fill_method=None)
            for col in index_df.columns
        }
    ).reindex(index_df.index)

    # Remove first row (NaN from pct_change)
    returns_df = returns_df.iloc[1:]

    return returns_df


def calculate_embi_returns(end_date=None, data_dir=DATA_DIR):
    """
    Calculate EMBI returns from index data.

    Parameters
    ----------
    end_date : str, optional
        End date for the data
    data_dir : Path
        Directory containing the data files

    Returns
    -------
    dict
        Dictionary with DataFrames:
        - 'returns': Daily returns for aggregate indices
        - 'country_returns': Daily returns for country indices
    """
    data_dir = Path(data_dir)

    print(">> Calculating EMBI returns...")

    # Load data
    total_return_df = pull_bbg_embi.load_embi_total_return(data_dir=data_dir)
    country_df = pull_bbg_embi.load_embi_country(data_dir=data_dir)

    # Prepare data
    total_return_df = prepare_data(total_return_df, TOTAL_RETURN_MAPPING)
    country_df = prepare_data(country_df, COUNTRY_MAPPING)

    # Filter by end date if specified
    if end_date:
        date = pd.Timestamp(end_date).date()
        total_return_df = total_return_df.loc[:date]
        country_df = country_df.loc[:date]

    # Compute returns
    returns_df = compute_returns(total_return_df)
    country_returns_df = compute_returns(country_df)

    print(f">> Aggregate records: {len(returns_df):,}")
    print(f">> Country records: {len(country_returns_df):,}")

    return {
        "returns": returns_df,
        "country_returns": country_returns_df,
    }


def load_embi_returns(data_dir=DATA_DIR):
    """Load calculated EMBI returns from parquet file."""
    path = data_dir / "embi_returns.parquet"
    return pd.read_parquet(path)


def load_embi_country_returns(data_dir=DATA_DIR):
    """Load calculated country EMBI returns from parquet file."""
    path = data_dir / "embi_country_returns.parquet"
    return pd.read_parquet(path)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    results = calculate_embi_returns(data_dir=DATA_DIR)

    results["returns"].to_parquet(DATA_DIR / "embi_returns.parquet")
    print(">> Saved embi_returns.parquet")

    results["country_returns"].to_parquet(DATA_DIR / "embi_country_returns.parquet")
    print(">> Saved embi_country_returns.parquet")


if __name__ == "__main__":
    main()
