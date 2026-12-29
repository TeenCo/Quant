# Round 6 readiness

On 2026-12-26 the [[Sequential screening engine]] completed 24 fixed full-window momentum replays, two BTC hourly repeats and three hourly four-market replays. Only the timing and input checks were requested. No parameter tuning, model selection, ranking, retention decision or Round 6 launch occurred. Earlier archives remain separate.

## What changed in the data

Development is limited to November 2020 through November 2021 inclusive UTC. The six screening frames start at 15m. The combined count of available opens with 13 clean prior observations rose from 162,994 to 190,370. This is coverage across correlated histories, not independent samples. Weekly EURUSD still has zero eligible origins. Each weekly crypto series has three and weekly AAPL has nine.

|Market|15m|30m|1h|4h|1d|1w|
|---|---:|---:|---:|---:|---:|---:|
|AAPL|6,781|3,330|1,532|222|189|9|
|EURUSD|23,250|11,628|5,700|1,085|28|0|
|BTCUSDT|37,693|18,781|9,323|2,227|281|3|
|ETHUSDT|37,693|18,781|9,323|2,227|281|3|

- AAPL uses a separate regular-session source throughout. The prior Pitrading series and replacement have different price levels. Never paste individual replacement prices into the earlier series. Quarantine both sides of duplicate timestamps, removing 46 regular-session records. Complete daily bars rose from 4 to 260 out of 272. Across 272 dates, median absolute closing difference from independent Yahoo daily closes was 0.81 bp and maximum 33.08 bp. The final trade and closing auction may differ. The exact upstream venue and corrections history are unverified.
- EURUSD uses original time-ordered Dukascopy bid and ask events. A calendar minute without a quote update does not establish an outage. Require observed opening and final minutes and reject within-session quote silence longer than 300 seconds. This is a declared quality convention for event data. No interpolation or invented quotes. Observed counts remain available. Direct historical vendor-file requests timed out, so the residual gaps lack independent confirmation. Keep weekly FX in cash.
- Binance spot uses exchange-published 15m archives checked against SHA-256 files, then aggregates to longer periods. Missing buckets, malformed end timestamps, unavailable opens and incomplete periods remain flagged or absent. No retired minute strategies or derived minute frames were restored.
- The new loader validates hashes. Signal timing and post-trade quality flags are unchanged. Currency conversion, revisions, historical arrival latency and instrument survivorship are unresolved. Retain all inputs privately. No redistribution rights were assessed.

## Size and execution checks

Every fill includes one adverse tick, 0.01 for AAPL and crypto or 0.00001 for EURUSD. Per-side fees are 1, 10 and 0.35 bp respectively. FX uses ask buys and bid sells. AAPL and crypto have no further spread allowance. The fixed $10,000 account keeps the existing turnover ceiling, risk limits and neural multipliers. Uncovered spot and equity shorts are blocked.

|Market|Assumption|Trades|Size rejections|Blocked shorts|Unverified trades|
|---|---|---:|---:|---:|---:|
|AAPL|Whole shares|176|1,309|1,074|0|
|EURUSD|1,000 base units minimum and conservative 1,000-unit increments|0|8,450|0|0|
|BTCUSDT|10 USDT floor, dated lot step|1,962|3,900|5,475|11|
|ETHUSDT|10 USDT floor, dated lot step|2,027|4,241|5,286|10|

BTC step changes from 0.000001 to 0.00001 and ETH from 0.00001 to 0.0001 on 2021-08-26 at 06:00 UTC. The 10 USDT historical scenario avoids applying the current 5 USDT minimum retrospectively. Precise daily historical filters and account-specific permissions are not fully established. The recent snapshot supplies maximum quantity guardrails only. EURUSD increments are deliberately conservative. The exact account step needs confirmation.

The independent audit checked both quantity grids and the prior five minutes of volume-weighted reference prices for spot buys. The lowest observed price over the reference and holding interval bounds potential exit notional. Of 4,165 trades, 176 met whole-share requirements and 3,968 met the crypto reference checks. The remaining 21 crypto trades have suspect data. Keep them out of claims about execution. Size checks cannot guarantee fills or model queue position, fees charged in base asset, latency, market impact or account restrictions. No live orders were placed.

## Serial throughput

One strategy here is one full-period replay of a declared rule and execution policy. The same momentum fixture was reused for workload measurement. Reusing the rule across markets does not create independent hypotheses. Timings include input validation, forecasts, dynamic exits, portfolio accounting and writing ledgers. The reference audit ran separately.

|Frame|Seconds for four separate markets|Trades|Markets with 30 or more trades|
|---|---:|---:|---:|
|15m|54.48|0|0|
|30m|28.77|2,339|2|
|1h|12.65|1,407|3|
|4h|4.58|354|2|
|1d|0.79|64|0|
|1w|0.16|1|0|

One complete 24-cell batch took 101.43 seconds and 103.78 MB. Eleven cells stayed in cash. This batch includes their cost. With 70% time availability and at most 80% of the starting 82.3 GB free space, 596 batches fit in one day by arithmetic. A planning budget of 500 rule sets across the grid gives 12,000 market and timeframe evaluations and about 52 GB of logs. Only seven cells reached 30 trades for this fixture. The engine cannot promise that number for a different family.

The hourly four-market portfolio took 11.45–14.82 seconds over three runs. Using the slowest run gives about 4,081 replays per day under the same allowances. It is an alternative workload. This portfolio had −0.823% net, −4.22 annualized Sharpe, 0.833% marked maximum drawdown, 1,407 trades, profit factor 0.727, realized R:R 1.147 and 23,038 cash decisions. Fees were $69.54 and tick cost $3.11. Seven trades had suspect inputs. These are fixture diagnostics with no evidence of an edge. See [[Execution cost validation protocol]] and [[Edge validation]].

## Source assessment

Grades address only the specified claim. Metadata, announcements and public files were checked on 2026-12-26. Recency and novelty are separate from support.

- [US minute bars](https://huggingface.co/datasets/Ashutosh53/OHLCV-1m) at revision c3caa828b462249015462ef9a13f20271fe1b873. Grade 5 for observed Apple minute coverage. Reviewed the dataset card and selected Parquet row groups. Historical, new to this screen. [Yahoo daily history](https://finance.yahoo.com/quote/AAPL/history/) chart response, grade 4 for closing-price comparison only. Historical, new comparison.
- [Dukascopy tick mirror](https://huggingface.co/datasets/Henrik404/dukascopy-ticks), grade 4 for observed quotes. Reviewed local historical files in event order, existing source. [Binance public data](https://github.com/binance/binance-public-data), grade 2 for supplied 15m bars. Reviewed the archive instructions and checksummed monthly files. Historical, new resolution.
- [Binance August 2021 adjustment](https://www.binance.com/en/support/announcement/detail/6925d618ab6b47e2936cc4614eaad64b), grade 1 for the two step changes. [2023 order minimum change](https://www.binance.com/en/support/announcement/detail/c4706c73b805423a8d36be948e297603), grade 4 for inferring the earlier floor. Reviewed the historical vendor announcements. [Spot filters](https://github.com/binance/binance-spot-api-docs/blob/master/filters.md), grade 2 for current filter mechanics. Reviewed the relevant sections and current public exchangeInfo response. New evidence for this engine.
- [Dukascopy JForex manual](https://www.dukascopy.com/media/pdf/JForex_QSM_Europe_EN.pdf) and [order controls](https://wiki.dukascopy.com/en/manuals/jforex4-desktop/new-order), grade 3 for minimum and configurable amount step. Reviewed manual excerpts and vendor controls. Historical and current, newly consulted. [NYSE Arca trading units exhibit](https://www.sec.gov/files/rules/sro/nysearca/2025/34-104327-ex5.pdf), grade 3 for a whole-share convention. Reviewed the filing excerpt. Later than the window and new to this screen. Neither verifies a specific broker account.
