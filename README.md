# Sovereign Bonds

Daily returns of JP Morgan's US dollar bond indices for emerging markets.

> **We have not pulled these data yet,** and most tickers still have to be confirmed on a Bloomberg terminal. [The notes](docs_src/replication_notes.md#tickers) list what to check.

## What you get

| File in `_data/` | Content |
|---|---|
| `ftsfr_embi_returns.parquet` | 11 indices: EMBI Global, EMBI Global Diversified, CEMBI (corporate bonds), and EMBI for Brazil, Mexico, Russia, Turkey, South Africa, Indonesia, Colombia and China |

Columns: `unique_id` (the index), `ds` (date) and `y` (return, as a decimal).

## Quickstart

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and a Bloomberg Terminal, open on the same computer.

```bash
git clone https://github.com/ftsfr/sovereign_bonds.git
cd sovereign_bonds
BLOOMBERG_TERMINAL_OPEN=1 uv run --extra bloomberg doit
```

In PowerShell, the last line is `$env:BLOOMBERG_TERMINAL_OPEN=1; uv run --extra bloomberg doit`.

The files are written to `_data/`, and a site with charts and documentation to `docs/index.html`.
Later, `uv run doit` rebuilds from the Bloomberg files in `_data/` without a terminal.

## Before you use the data

- **These are index returns,** an input to the portfolios of Borri and Verdelhan (2011) and not a replication of them.
- **Returns are simple and not in excess** of the risk-free rate.
- **Nothing is filled.** After a gap in the quotes, the first return covers more than one day.

## Method

`return = price_t / price_{t-1} - 1`, where `price_{t-1}` is the previous quote of the same index.

## Data sources

- **Bloomberg:** JP Morgan index data. They are licensed and must not be redistributed.

## References

- Borri, N., and A. Verdelhan (2011). "Sovereign Risk Premia." Working paper.
- He, Z., B. Kelly, and A. Manela (2017). "Intermediary Asset Pricing: New Evidence from Many Asset Classes." *Journal of Financial Economics* 126(1), 1-35.

## More

- [Replication notes](docs_src/replication_notes.md): the method in detail, comparisons with the papers, and limits of the data
- [Changelog](CHANGELOG.md): changes to the data
