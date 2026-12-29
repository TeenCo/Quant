# US minute history

The private [data directory](market_data/composite/) spans November 2020 through October 2025. This acquisition is independent of model evaluation. Do not feed the wider period to the strategy engine.

## What to read

- [SPX](market_data/composite/SPX/manifest.json) contains S&P 500 index bars at the eight intervals in [HISTORY.md](HISTORY.md). The [public input](https://huggingface.co/datasets/thillsss/SPX-MES-VIX-data) labels times Central. The conversion interprets them as Chicago wall time. Index volume is null. The 487,922 regular-session minutes leave 118 gaps. Across 1,256 days the median absolute difference between the last intraday close and the Yahoo daily close was 0.91 basis points, with a maximum of 15.98. Closing calculations can continue after 16:00 Eastern.
- [IXIC daily](market_data/composite/IXIC_daily.csv) and [GSPC daily](market_data/composite/GSPC_daily.csv) come from Yahoo Finance chart responses for ^IXIC and ^GSPC. Both have 1,256 daily observations. IXIC is the Nasdaq Composite. COMP in a US stock file can identify a company and must never stand in for the index.
- [Coverage](market_data/composite/coverage.csv) is a union of possible Nasdaq listings. Columns show which snapshots support a ticker and how many usable minutes were found per month. A year alone denotes a FinanceDatabase snapshot. A zero is an absence of accepted rows under that exact symbol. It does not identify a trading halt, IPO date or delisting.
- [Monthly stock files](market_data/composite/regular/) retain other US stocks too, so that future membership corrections can be applied without downloading prices again. Read by ticker. UTC epoch minutes give the opening time and exclusive end. The September 2025 split is between monthly files. Sparse minutes stay missing.

Example DuckDB query from the workspace root

```sql
SELECT * FROM read_parquet('market_data/composite/regular/20*.parquet')
WHERE ticker='MSFT' ORDER BY start_minute;
```

## Evidence and limits

[OHLCV-1m](https://huggingface.co/datasets/Ashutosh53/OHLCV-1m/tree/c3caa828b462249015462ef9a13f20271fe1b873/data) is the existing Apple repair source. The original five-year Apple file used Findra. Do not splice their price levels. nasdaq_fetch.py checks monthly SHA-256 against the saved Hugging Face tree. nasdaq_minutes.py uses the Apple session calendar, skips off-minute records, removes all copies of repeated ticker minutes and rejects inconsistent OHLC, nonpositive prices and invalid volume. No inference about timestamp of receipt, revisions, trade venue or corporate action adjustment is warranted.

nasdaq_coverage.py matches tickers in [abbadata](https://github.com/abbadata/stock-tickers) snapshots from November 2020 and January 2021, [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase) exchange records and [Nasdaq listings](https://github.com/datasets/nasdaq-listings) snapshots from October 2024 through November 1, 2025. The latter include security descriptions used to screen instrument types. The earlier sources have less detail. Names and symbols can change or be reused. Snapshot dates are retrieval or commit dates, not effective dates. The union can contain ineligible issues and omit former members. Never use it to establish historical membership or as a survivorship-free universe. Verify rights before redistribution or commercial use.

## Verified totals

[Local DuckDB views](market_data/composite/markets.duckdb) expose stock_minutes, candidates, candidate_minutes and spx_minutes. Run nasdaq_verify.py to refresh absolute paths after a move. The 60 monthly counts reconcile to 1,555,732,691 US stock rows. Of 7,568 candidates, 7,522 match 585,066,358 rows, 1,961 appear in all 60 months and 65 reach the original Apple count. This feed gives Apple 485,213 minutes. The original Apple files are unchanged.
