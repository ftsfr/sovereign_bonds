# Sovereign Bonds - JP Morgan EMBI

Daily returns of JP Morgan's US dollar emerging market bond indices: EMBI (sovereign bonds) and CEMBI (corporate bonds).

These are index returns. They are an input to the sovereign bond portfolios of Borri and Verdelhan (2011), not a replication of them: see [Relation to the papers](#relation-to-the-papers).

**Status.** The data have not been pulled yet, and most tickers still have to be confirmed on a Bloomberg terminal: see [Tickers](#tickers).

## Method

```
Return_t = Price_t / Price_{t-1} - 1
```

- **Units.** Returns are decimals: 0.01 is 1%. This is the convention of the return files in the other ftsfr pipelines.
- **Missing days.** `Price_{t-1}` is the previous quote of the same series. A series has no return on a day without a quote, and the first return after a gap covers more than one day. Nothing is filled.
- **First and last quotes.** A series starts at its second quote and has no returns after its last one. An index that JP Morgan stops publishing ends there.
- **Missing tickers.** xbbg leaves out an unknown ticker without a message. The pull and the calculation both stop with an error that names it.

## Indices

### Aggregate Indices

- **EMBI_Global**: JP Morgan EMBI Global
- **EMBI_Global_Diversified**: JP Morgan EMBI Global Diversified
- **CEMBI_Corporate**: JP Morgan CEMBI (corporate bonds, not sovereign)

### Country Indices

- EMBI_Brazil
- EMBI_Mexico
- EMBI_Russia
- EMBI_Turkey
- EMBI_South_Africa
- EMBI_Indonesia
- EMBI_Colombia
- EMBI_China

## Tickers

For each ticker, check on the terminal (`DES`): the name, that it is a total return index and not a price index, the currency, and the first and last dates. The tickers are set in `src/pull_bbg_embi.py`, and their names in `src/calc_embi_returns.py`.

| Ticker | Used as | Public source | Still to check |
|---|---|---|---|
| `JPEIDIVR` | EMBI_Global_Diversified | [JP Morgan factsheet](https://www.jpmorgan.com/content/dam/jpm/cib/complex/content/markets/composition-docs/pdf-27.pdf) (7 September 2023) | Total return, dates |
| `JPEIGLBL` | EMBI_Global | [Two Sigma, *Forecasting Factor Returns*](https://www.twosigma.com/wp-content/uploads/Forecasting-Factor-Returns.FINAL_-2.pdf), index table | Total return |
| `JPMCEMBI` | CEMBI_Corporate | None found. BlueBay's [2015 credit guide](https://www.rbcbluebay.com/globalassets/insights---in-page-content/visual-guide-higher-yielding-credit-universe.pdf?id=3944) gives `JCMDCOMP` for the CEMBI Diversified (USD unhedged) | Everything; compare with `JCMDCOMP` |
| `JPEIBRAZ` | EMBI_Brazil | None found | Everything |
| `JPEIMEX` | EMBI_Mexico | None found | Everything |
| `JPEIRUSS` | EMBI_Russia | None found | Everything |
| `JPEITKEY` | EMBI_Turkey | None found | Everything |
| `JPEISAFR` | EMBI_South_Africa | None found | Everything |
| `JPEIINDN` | EMBI_Indonesia | None found | Everything |
| `JPEICOLO` | EMBI_Colombia | None found | Everything |
| `JPEICHIN` | EMBI_China | None found | Everything |

### Adding a local currency index

There is no local currency series. An earlier version of the code used `JPGCCOMP` as "GBI-EM Global Composite (Local Currency)", but public documents give that ticker for the EMBI Global Diversified family, in US dollars: BlueBay's [2015 credit guide](https://www.rbcbluebay.com/globalassets/insights---in-page-content/visual-guide-higher-yielding-credit-universe.pdf?id=3944) ("EMBI Global Diversified - USD Unhedged"), RBC BlueBay's [January 2022 credit guide](https://www.rbcbluebay.com/globalassets/documents/a-visual-guide-to-the-credit-universe-jan22.pdf) ("EMBI Global Diversified Index") and a BNP Paribas Easy factsheet of June 2024.

These GBI-EM tickers are in public documents and are the place to start:

| Ticker | Index | Source |
|---|---|---|
| `JGENLUAA` | GBI-EM Global, total return in USD, net of tax | [JP Morgan, *GBI-EM Net-of-Tax Analytics*](https://www.jpmorgan.com/content/dam/jpm/cib/complex/content/markets/index-research/JPMorgan-Index-Perspectives-GBI-EM-Net-of-Tax-Analytics.pdf), Figure 6 |
| `JGENJBNG` | GBI-EM Global, total return in local currency, net of tax | Same |
| `JGENVUUG` | GBI-EM Global Diversified (currency and tax basis not stated there) | [RBC BlueBay, January 2022](https://www.rbcbluebay.com/globalassets/documents/a-visual-guide-to-the-credit-universe-jan22.pdf) |
| `JGENBDUU` | GBI-EM Broad Diversified, USD unhedged (tax basis not stated there) | [BlueBay, 2015](https://www.rbcbluebay.com/globalassets/insights---in-page-content/visual-guide-higher-yielding-credit-universe.pdf?id=3944) |

On the terminal, check the name, that it is a total return index, whether it is before or after withholding tax, and the currency. Then add the ticker to `TOTAL_RETURN_TICKERS` in `src/pull_bbg_embi.py` and to `TOTAL_RETURN_MAPPING` in `src/calc_embi_returns.py`, with the currency in the series name.

## Data Sources

- **Bloomberg**: JP Morgan index data. The data are licensed and must not be redistributed.

## Outputs

- `ftsfr_embi_returns.parquet`: daily returns, as decimals, for all indices (`unique_id`, `ds`, `y`)

## Requirements

- Bloomberg Terminal running
- Python 3.12, which uv installs if it is missing
- For a Bloomberg pull, `xbbg` 0.7.7 and Bloomberg's `blpapi`: run `uv run --extra bloomberg doit`
- xbbg 0.7.7. The code reads the column layout of that version; later versions return another type of table. It also needs Bloomberg's `blpapi` package, which is installed from Bloomberg and not from PyPI.

## Setup

1. Ensure Bloomberg Terminal is running
2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). On the first run it installs Python and every
   package, at the versions in `uv.lock`
3. Run pipeline: `uv run doit`

`doit` asks whether the terminal is open. Type `y` to pull, press Enter to use the data on disk, or type `n` or `quit` to exit. To skip the question, set `BLOOMBERG_TERMINAL_OPEN=1` (pull) or `SKIP_BLOOMBERG=1` (use the data on disk) in the shell. A `.env` file does not work for these two.

After a successful pull, `doit` treats the raw files as up to date and does not pull again. To refresh them, run `doit forget pull` and then `doit`.

The tests use synthetic prices and need no Bloomberg data: `uv run pytest`.

## Relation to the papers

**Borri and Verdelhan (2011), "Sovereign Risk Premia"** (page numbers from the February 2012 version) study how risk aversion affects sovereign bond prices and defaults. **He, Kelly and Manela (2017)** use the six portfolios of that paper as their sovereign bond test assets (p. 9). This pipeline builds none of the portfolios:

| | Borri and Verdelhan | Here |
|---|---|---|
| Assets | EMBI indices of 41 countries, at most 35 at a time (pp. 7, 11) | 8 country indices and 3 aggregates |
| Returns | Monthly log returns in excess of the risk-free rate (p. 9) | Daily simple returns, not in excess |
| Portfolios | Six, rebalanced monthly: two groups by beta to US equity over 200 days, then three by S&P rating (p. 10) | None |
| Sample | January 1995 to May 2011 (p. 12) | From 1994, or a series' first quote |

Building the portfolios would need all the country indices, the history of S&P ratings, a risk-free rate and a US equity return.

Results reported in the paper, which are not computed here:

- Average excess returns of the six portfolios range from 4% to 15% a year (p. 3)
- Countries with a higher beta to US equity or corporate bond returns have higher average excess returns
- Market prices of risk are positive and significant
- Borrowing in international capital markets exposes emerging countries to US business cycle risk

## What was fixed in December 2026

Found by review, before any data were pulled:

- `JPGCCOMP`, a US dollar index, was labelled as a local currency index. Removed.
- `JPEIDIV` is now `JPEIDIVR`, the ticker in JP Morgan's factsheet. The three spread series were removed: no output used them, two of their tickers had no public source, and `JPEMSOSD` was labelled EMBI Global but is EMBI Plus.
- `pct_change` filled missing prices, so a day without a quote got a 0% return and a series that ended kept returning 0% to the end of the sample.
- The interactive chart compounded percentages as if they were decimals. With synthetic data the charted value fell to about zero and was negative on many days.
- Returns were in percent. They are now decimals.
- Unknown tickers disappeared without an error.
