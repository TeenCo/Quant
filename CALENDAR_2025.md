# Ten-month data panel

Use the local market_data/2025 folder. Each symbol has in_sample and out_of_sample subfolders with 1m, 5m, 15m, 30m, 1h, 4h, 1d and 1w CSVs. The older pilot remains separate.

| UTC window | BTCUSDT | ETHUSDT | EURUSD | AAPL |
|---|---:|---:|---:|---:|
| Jan 1 to Sep 1 exclusive, minute bars |349920|349920|247288|62154|
| Sep 1 to Nov 1 exclusive, minute bars |87840|87840|64375|16645|

These are calendar partitions. Bars crossing a boundary are omitted. Each timestamp is the nominal UTC opening time. end_exclusive is the nominal close, not proof of receipt. Execution at that exact boundary may be optimistic. A complete weekly history here has only 34 training weeks, below the current engine minimum of 65 bars. Daily AAPL and EURUSD clear the five-period threshold after warmup. Check activity for each rule.

## Loading the training data

Use the interpreter in [ENGINE.md](ENGINE.md). This example runs only if you choose to start a search.

```powershell
rtk proxy $python research_engine.py --bars market_data/2025/BTCUSDT/in_sample/1h.csv --trials 10
```

The calendar loader checks the training checksum and time limits. It uses all eight months before the 50-bar warmup deduction and refuses out_of_sample files. It does not evaluate the holdout. Freeze strategies and costs before a separate final evaluation. There is no claim of profitability.

## Coverage and sources

- [Binance spot archives](https://github.com/binance/binance-public-data) supply BTCUSDT and ETHUSDT. The 20 monthly ZIP files passed published SHA-256 checks. Timestamps are microseconds. Both symbols have 24-hour days and Monday UTC weeks.
- [Dukascopy tick mirror](https://huggingface.co/datasets/Henrik404/dukascopy-ticks/tree/main/data/EURUSD) supplies EURUSD_2025-01.parquet through EURUSD_2025-10.parquet. Bars are bid quotes divided by 100000. No traded volume is inferred. Sessions start at 17:00 New York time Sunday through Thursday. The UTC split omits the FX session and trading week spanning September 1 where applicable. Partial FXCM downloads are excluded.
- [Findra OHLCV](https://huggingface.co/datasets/valtermedeiros/ohlcv) supplies 1m/stocks/AAPL.parquet. Only source iex rows are used. The naive 09:30–15:59 timestamps are interpreted as Eastern. Prices appear adjusted and adjustment lineage is unverified. These are single-venue observations. Sessions follow the [2025 exchange calendar](https://ir.theice.com/press/news-details/2024/NYSE-Group-Announces-2025-2026-and-2027-Holiday-and-Early-Closings-Calendar/default.aspx) including the [January 9 closure](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2025-1) and July 3 early close. Intraday bars start at 09:30 local, dropping short final buckets. Daily and weekly bars use all regular-session minutes.

## Gaps and reproduction

manifest.json records source checksums, monthly observed and scheduled minutes, bar counts, complete counts and partition checksums. Its first and end fields are Unix minutes. missing.csv records scheduled minutes with no observation. Holidays and quote inactivity can contribute, particularly New Year in FX. No prices are filled. Empty buckets are omitted. Each aggregate includes observed and expected minute counts. The first and last observed quotes or trades supply open and close. A sparse bar may therefore span less than its nominal interval. The engine blocks fills at a missing opening minute and flags gaps before a bar. Indicators still use available bars, so elapsed time between observations can vary. Evaluate execution quality independently before trusting sparse feeds.

The ignored market_data/common directory contains AAPL.parquet, the ten monthly EURUSD files and a local DuckDB package. Binance ZIPs remain under market_data/binance. Run calendar_data.py with pandas, NumPy, tzdata and DuckDB to rebuild from cached inputs. Use verify_calendar.py for file checks and python -m unittest test_engine test_timeframes for regression tests. Raw files and derived bars stay local. Redistribution rights and point-in-time price adjustments have not been independently established.
