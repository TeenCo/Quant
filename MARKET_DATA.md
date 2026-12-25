# Multi-timeframe pilot

All files live under the ignored market_data directory. This is a set of separate samples for checking the pipeline. Their dates do not align for cross-market analysis. No live feed, tick coverage or redistribution rights are implied.

| Folder | Input dates | 1m | 5m | 15m | 30m | 1h | 4h | 1d | 1w |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| binance/BTCUSDT | 2025-01-01 through 2025-03-31 |129600|25920|8640|4320|2160|540|90|12|
| binance/ETHUSDT | same |129600|25920|8640|4320|2160|540|90|12|
| fxcm/EURUSD | 2020-02-02 through 07 intraday, four weeks in February daily |7154|1401|450|218|105|20|20|4|
| firstrate/AAPL | 2026-12-07 through 18 |3900|780|260|130|60|10|10|2|
| lse/BTCUSD and lse/ETHUSD each | 2017-08-17 through 2026-10-17 with gaps | | | | | | |3191|447|

## Using the files

Use the Python interpreter in [ENGINE.md](ENGINE.md). With PowerShell, for example,

```powershell
rtk proxy $python research_engine.py --bars market_data/binance/BTCUSDT/1h.csv --trials 10
rtk proxy $python research_engine.py --bars market_data/fxcm/EURUSD/1m.csv --longest --trials 10
rtk proxy $python research_engine.py --bars market_data/firstrate/AAPL/15m.csv --trials 10
rtk proxy $python -m unittest test_engine test_timeframes
```

The loader rejects gaps by default. Use --longest for the longest uninterrupted stretch or --start and --until for UTC dates with the upper bound exclusive. Use a fresh checkpoint for a different date range. At least 65 candles are required to run and at least 188 for five full scoring periods after warmup and holdout. The engine now measures time in selected bars. Each signal trades the next bar open to close. Default costs are placeholders and the current engine does not model bid/ask execution or stock adjustments. Do not compare simulated returns across these feeds without addressing those differences.

## Sources and conventions

Each CSV has UTC open time, exclusive end time and OHLCV. End time is the earliest theoretical completion time. Receipt times and revision histories are unavailable for the downloaded samples. A manifest records counts, source and detected gaps. Never assume a candle was observable before completion.

- [Binance public data](https://github.com/binance/binance-public-data) spot monthly klines, checked against published SHA-256 files. Run crypto_bars.py to reuse the cached archives. Monday UTC weeks. Base asset volume.
- [FXCM minute quotes](https://candledata.fxcorporate.com/m1/EURUSD/2020/6.csv.gz) saved as eurusd.gz and [daily quotes](https://candledata.fxcorporate.com/D1/EURUSD/2020.csv.gz) as eurusd-2020-daily.gz. [Source guide](https://github.com/fxcm/MarketData/blob/master/CandleData/README.md). Bid OHLC only, volume unavailable. Session anchor 22:00 UTC for this winter sample. Excludes Saturday-labelled daily records. Weeks run Sunday evening through Friday evening. Intraday coverage has 46 missing minutes in 40 gaps. No forward filling.
- [FirstRate Data](https://firstratedata.com/free-intraday-data) [Apple sample](https://x01.frd-data.com/frd_sample_stock_AAPL.zip). Regular session 09:30–16:00 US Eastern, UTC minus five for these dates. Only complete intraday buckets from the session open. Final 30 minutes omitted at 1h and final 150 minutes omitted at 4h. Vendor daily candles feed weekly totals. Run session_bars.py against the local archive and FXCM files. Its offsets are specific to these winter dates.
- Local LSE crypto daily JSONL. Run timeframes.py to rebuild. Excludes three invalid lows per pair plus gaps already present. USD labels are preserved independently of Binance USDT. Daily bars cannot supply intraday history.

The raw archives stay local. The FXCM and Apple downloads are dated samples. Inspect a replacement file before reusing session assumptions.
