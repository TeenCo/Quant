# Five years of candles

The data lives under market_data/history. All 64 compressed Parquet files cover the same requested window, split at 00:00 UTC on 1 September 2025. The in_sample folder spans November 2020 through August 2025 (58 months). The out_of_sample folder spans September and October 2025. For the original eight-month training period use --start 2025-01-01. The original [ten-month files](CALENDAR_2025.md) are unchanged.

| Market | Minute observations | Scheduled minutes without observations | Training weeks | Holdout weeks |
|---|---:|---:|---:|---:|
| BTCUSDT | 2,628,011 | 1,429 | 252 | 8 |
| ETHUSDT | 2,628,010 | 1,430 | 252 | 8 |
| EURUSD | 1,861,306 | 17,894 | 252 | 8 |
| AAPL | 473,589 | 14,451 | 252 | 9 |

Each instrument folder contains a manifest with counts and SHA-256 digests, missing.parquet with UTC epoch minutes t, and 1m, 5m, 15m, 30m, 1h, 4h, 1d and 1w files in each split. start_minute and end_minute count minutes since the Unix epoch, end exclusive. The columns open, high, low, close, volume, source, observed, expected and open_available identify prices, volume where available, feed, actual versus scheduled minute counts and presence of the opening minute. No filling. Missing slots can represent holidays, illiquidity or outages. Sparse bars use the first and last observed prices, and wholly empty buckets are omitted. Nominal timestamps give no assurance of when a quote was received.

## Usage

Use the PowerShell interpreter from [ENGINE.md](ENGINE.md). The reader uses pandas, tzdata and the DuckDB package installed in market_data/common/deps. This command starts a new search if run. For minute bars use bounded dates on a memory-constrained computer.

```powershell
rtk proxy $python research_engine.py --bars market_data/history/BTCUSDT/in_sample/1h.parquet --start 2025-01-01 --checkpoint market_data/history/BTCUSDT/jan-aug-hourly.sqlite --trials 10
```

history_reader.py checks the checksum, applies the date filter, refuses holdout inputs and prevents a second percentage split. The engine does not model sparse-feed execution exactly. Review data gaps and fee assumptions before interpreting a ranking. No strategy has been selected using the new holdout. Weekly holdout results have very few observations.

## Lineage

- [Binance public data](https://github.com/binance/binance-public-data) supplies spot minute klines. Each monthly archive passed the published checksum. Twelve records with malformed end times were isolated as excluded CSV files. Milliseconds switch to microseconds in 2025.
- [Dukascopy tick mirror](https://huggingface.co/datasets/Henrik404/dukascopy-ticks/tree/main/data/EURUSD) supplies bid quotes, scaled by 100000. Trading days start at 17:00 New York time on Sunday through Thursday. Volume is absent. Quotes are not depth updates.
- [Findra OHLCV](https://huggingface.co/datasets/valtermedeiros/ohlcv) supplies Apple. The source changes from pitrading through March 4, 2022 to iex from March 7. Check price adjustments and volumes separately across this break. Local exchange times are interpreted as Eastern. Calendar sources cover [2020–22](https://ir.theice.com/press/news-details/2019/NYSE-Group-Announces-2020-2021-and-2022-Holiday-and-Early-Closings-Calendar/default.aspx), [2022–24](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx), [2025](https://ir.theice.com/press/news-details/2024/NYSE-Group-Announces-2025-2026-and-2027-Holiday-and-Early-Closings-Calendar/default.aspx) and [January 9, 2025](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2025-1).
- Intraday buckets start at the session open. Short trailing intervals are omitted, including the final 150 minutes of a regular Apple session for 4h bars. Daily and weekly bars include those minutes. Bars crossing split boundaries are discarded. The late Sunday FX open can place a week across the September cutoff.
- five_year_fetch.py caches missing archives. history_minutes.py normalizes months. history_frames.py aggregates and verifies each split. These scripts reuse the original Apple file and public archives in market_data. No LSE credentials are needed. Keep data local.

## Level 2

The independent Bybit spot feed uses market_data/bybit_spot_200. bybit_year.py requests daily BTCUSDT and ETHUSDT ZIP archives from 1 July 2025 through 30 June 2026. Each sidecar records the URL, compressed size, hash and initial snapshot. status.json records completed batches. check_depth.py reads the ZIP members to EOF and records CRC checks, message counts and boundary timing in checks.jsonl.

The [Bybit snapshot and delta protocol](https://bybit-exchange.github.io/docs/v5/websocket/public/orderbook) describes the published price-level feed. Reset the book at each replacement snapshot. Zero size deletes a level. Adjacent files can overlap by a few seconds. Deduplicate by exchange update identifiers and validate sequences before replay. CRC verifies file integrity only. The archives capture published updates, not individual order IDs or every matching-engine event. Bybit and Binance are different venues. Only July–October 2025 overlaps the five-year candle panel. Avoid looking at holdout outcomes during model development.


### Verified delivery

All 730 daily ZIPs passed CRC checks and date, symbol, size and digest-manifest reconciliation. BTCUSDT has 194,060,670 messages and ETHUSDT has 184,823,701. Combined compressed size is 49,999,573,973 bytes. See [verified counts](market_data/bybit_spot_200/status.json). Run depth_summary.py after check_depth.py to reconcile retried dates.

The median interval between the first 500 messages of each pair was 200 ms on March 18 and 19, 2026 and 100 ms on March 20 and 21. Daily counts first exceeded 500,000 on March 19 for both symbols. Normalize activity by elapsed time and inspect the transition before comparing periods. No full sequence replay was performed. No matching public year of AAPL or EURUSD depth was acquired.
