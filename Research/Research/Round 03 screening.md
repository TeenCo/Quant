# Round 03 screening

On 2026-12-26 the fixed screen evaluated 15,116,544 rules. Removing 23,432 repeats left 15,093,112 distinct combinations of instrument, direction and trade dates. Ignoring direction gives 7,546,556 instrument calendars. Many rules share exposures. These counts do not measure independent hypotheses.

## What was retained

The private ledger flags 5,152,057 unique paths with at least 30 trades, positive net P&L in at least two of three consecutive nearly equal blocks of bars and positive total net P&L after subtracting the largest winning trade. This permissive screen can capture market drift. All bars belong to the development sample.

The review CSV holds 903 examples. Within each market and direction, the screen took the first qualifying distinct schedules in a fixed permutation, up to four per combination of five vote polarities. Each had to differ from every previously retained schedule on at least 12% of evaluated bars. No performance sorting, training or parameter updates occurred.

## Diagnostics for the review set

Each column reports a separate median. Net covers the evaluated period, drawdown uses closing equity and profit factor uses net trades. Sharpe uses daily account returns including zero-yield cash days, annualized at 365 for crypto and 252 otherwise. Cash counts all untraded bars including unavailable opens.

|Market and side|Distinct|Flagged|Kept|Net|Sharpe|Max DD|Trades|PF|Cash|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|AAPL long|1,889,560|1,115,012|128|2.27%|0.90|2.00%|104|1.24|136|
|AAPL short|1,889,560|39,253|128|1.45%|0.59|2.24%|102|1.15|138|
|EURUSD long|1,889,524|49,856|128|0.31%|0.42|0.59%|117|1.10|132|
|EURUSD short|1,889,524|1,208,489|128|0.72%|0.91|0.57%|118|1.23|131|
|BTCUSDT long|1,883,736|1,056,266|128|11.45%|1.08|8.44%|182|1.22|181|
|BTCUSDT short|1,883,736|2,688|101|4.33%|0.44|9.17%|172|1.08|191|
|ETHUSDT long|1,883,736|1,680,317|128|19.15%|1.40|8.47%|180.5|1.29|182.5|
|ETHUSDT short|1,883,736|176|34|6.97%|0.61|9.34%|137.5|1.12|225.5|

## Rules and limits

The screen uses checksum-verified local daily inputs from November 2020 through November 2021 inclusive UTC. It skips 32 bars, leaves one complete bar between observation and entry, and trades open to close when at least three votes agree and the open is available. Each vote has nine horizons and two polarities. The five tests cover recent return, return ten bars earlier, candle body midpoint versus range midpoint, range relative to the preceding nine bars and earlier candle direction. See round03.py for exact offsets. This is one shared voting structure.

Each independent $10,000 account trades $2,000 per entry. Every fill pays one adverse tick of 0.01 for AAPL and Binance spot pairs or 0.00001 for EURUSD. Per-side fees are 1 bp for AAPL, 10 bp for crypto and 0.35 bp for EURUSD. Dukascopy bid bars omit the ask spread. Shorts are hypothetical. Borrow, funding, impact and capacity remain unverified. The fixed universe offers no survivorship control. Keep inputs private.

The audit checked the complete ID permutation and eligibility flags, then replayed every retained path and a systematic sample through the native engine. The earlier saved AAPL and ETH archive stayed separate. Follow [[Edge validation]] and [[Strategy engine development]] to register benchmark comparisons and selection-aware tests accounting for correlated trials before drawing conclusions. No independent validation occurred.
