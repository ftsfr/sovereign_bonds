# Changelog

## December 2026

These problems were found by review, before any data were pulled.

- `JPGCCOMP`, a US dollar index, was labelled as a local currency index. Removed.
- `JPEIDIV` is now `JPEIDIVR`, the ticker in JP Morgan's factsheet. The three spread series were removed: no output used them, two of their tickers had no public source, and `JPEMSOSD` was labelled EMBI Global but is EMBI Plus.
- `pct_change` filled missing prices, so a day without a quote got a 0% return and a series that ended kept returning 0% to the end of the sample.
- The interactive chart compounded percentages as if they were decimals. With synthetic data the charted value fell to about zero and was negative on many days.
- Returns were in percent. They are now decimals.
- Unknown tickers disappeared without an error.
