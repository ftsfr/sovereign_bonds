"""Tests of the pull checks, the returns and the chart on synthetic prices. They need no Bloomberg data."""

import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR / "src"))

import calc_embi_returns  # noqa: E402
import create_ftsfr_datasets  # noqa: E402
import generate_chart  # noqa: E402
import pull_bbg_embi  # noqa: E402

DATES = pd.bdate_range("2024-01-01", periods=8)

# file name -> mapping of the tickers it holds
FILES = {
    "embi_total_return": calc_embi_returns.TOTAL_RETURN_MAPPING,
    "embi_country": calc_embi_returns.COUNTRY_MAPPING,
}


def levels(name):
    """Prices of a series: a steady 1% a day, except the series with a story."""
    p = pd.Series(100 * 1.01 ** np.arange(len(DATES)), index=DATES)
    if name == "EMBI_Global":  # one missing day
        p.iloc[3] = np.nan
    if name == "EMBI_Russia":  # stops being published
        p.iloc[5:] = np.nan
    if name == "CEMBI_Corporate":  # starts late
        p.iloc[:4] = np.nan
    if name == "EMBI_Brazil":  # falls by more than 1% on some days
        p.iloc[:] = [100, 95, 97, 90, 99, 94, 101, 98]
    return p


def write_raw(data_dir, drop=()):
    """Raw files as pull_bbg_embi writes them, without the tickers in `drop`."""
    for file, mapping in FILES.items():
        df = pd.DataFrame(
            {f"{t} Index_PX_LAST": levels(n) for t, n in mapping.items() if t not in drop}
        )
        df.insert(0, "index", DATES.date)
        df.to_parquet(data_dir / f"{file}.parquet")


@pytest.fixture
def returns(tmp_path, monkeypatch):
    """The published file, one column per series."""
    write_raw(tmp_path)
    monkeypatch.setattr(create_ftsfr_datasets, "DATA_DIR", tmp_path)
    create_ftsfr_datasets.main()
    df = pd.read_parquet(tmp_path / "ftsfr_embi_returns.parquet")
    assert list(df.columns) == ["unique_id", "ds", "y"]
    return df.pivot(index="ds", columns="unique_id", values="y")


def test_returns_are_decimals(returns):
    assert returns["EMBI_Mexico"].dropna().to_numpy() == pytest.approx([0.01] * 7)


def test_gap_has_no_row_and_the_next_return_covers_it(returns):
    r = returns["EMBI_Global"].dropna()
    assert DATES[3] not in r.index
    assert r[DATES[4]] == pytest.approx(1.01**2 - 1)
    assert (1 + r).prod() == pytest.approx(1.01**7)


def test_ended_series_has_no_returns_after_its_last_quote(returns):
    assert returns["EMBI_Russia"].dropna().index.max() == DATES[4]


def test_late_series_starts_at_its_second_quote(returns):
    r = returns["CEMBI_Corporate"].dropna()
    assert r.index.min() == DATES[5]
    assert r.to_numpy() == pytest.approx([0.01] * 3)


@pytest.mark.parametrize("ticker", ["JPEIDIVR", "JPEIRUSS"])
def test_calc_names_a_missing_ticker(tmp_path, ticker):
    write_raw(tmp_path, drop=[ticker])
    with pytest.raises(ValueError, match=ticker):
        calc_embi_returns.calculate_embi_returns(data_dir=tmp_path)


def fake_xbbg(monkeypatch, drop=(), empty=()):
    """Replace xbbg by a bdh with the output of version 0.7.7: unknown tickers are left out."""

    def bdh(tickers, flds, start_date, end_date):
        cols = [(t, flds[0]) for t in tickers if t not in drop]
        if not cols:
            return pd.DataFrame()
        df = pd.DataFrame(100.0, index=DATES.date, columns=pd.MultiIndex.from_tuples(cols))
        for t in set(empty) & set(tickers):
            df[(t, flds[0])] = np.nan
        return df

    module = types.ModuleType("xbbg")
    module.blp = types.SimpleNamespace(bdh=bdh)
    monkeypatch.setitem(sys.modules, "xbbg", module)


def test_pull_names_every_ticker_without_data(monkeypatch):
    fake_xbbg(monkeypatch, drop=["JPEIDIVR Index", "JPEIMEX Index"], empty=["JPEICHIN Index"])
    with pytest.raises(ValueError) as error:
        pull_bbg_embi.pull_embi_data()
    for ticker in ["JPEIDIVR", "JPEIMEX", "JPEICHIN"]:
        assert ticker in str(error.value)
    assert "JPEIGLBL" not in str(error.value)


def test_pull_names_the_tickers_when_nothing_comes_back(monkeypatch):
    fake_xbbg(monkeypatch, drop=pull_bbg_embi.COUNTRY_TICKERS)
    with pytest.raises(ValueError, match="JPEIBRAZ"):
        pull_bbg_embi.pull_embi_data()


def test_pull_passes_with_all_tickers_and_calc_knows_them(monkeypatch):
    fake_xbbg(monkeypatch)
    data = pull_bbg_embi.pull_embi_data()
    for file, mapping in FILES.items():
        pulled = {c.split()[0] for c in data[file].columns if c != "index"}
        assert pulled == set(mapping)


def test_chart_ends_at_the_product_of_the_returns(returns, tmp_path, monkeypatch):
    monkeypatch.setattr(generate_chart, "DATA_DIR", tmp_path)
    monkeypatch.setattr(generate_chart, "OUTPUT_DIR", tmp_path)
    fig = generate_chart.generate_embi_cumulative_returns_chart()
    last = {trace.name: trace.y[-1] for trace in fig.data}
    assert set(last) == set(returns.columns)
    for file in ["embi_total_return", "embi_country"]:
        for name in FILES[file].values():
            p = levels(name).dropna()
            assert last[name] == pytest.approx(p.iloc[-1] / p.iloc[0]), name
