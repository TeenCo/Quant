# Seed 4 · fixed screening with forecasts

On 2026-12-26 the engine screened 12,500,000 seven-vote rules on each of four instruments in both directions. All 50 million instrument calendars were distinct within their markets, giving 100 million signed paths. The same rule IDs recur across markets and long and short share calendars. These correlated trials yielded 43,224,399 positive net results, 34,244,999 preliminary passes and 3,744 retained hypotheses. No winner was selected.

## Design

The fixed permutation and hashes are in market_data/seed_04/registration.json and the decoding instructions are in ENGINE.md. Keep all data and ledgers private. The five [[Round 03 screening]] votes now have two companions. At decision index t (entry index minus two), horizon k runs from 1 to 9. The sixth compares the close to the high-low midpoint at t−9−k. The seventh compares the absolute close-to-close return at t−k+1 with the preceding absolute return. Each vote can be inverted. Four or more votes trigger a trade on an available open.

The screen covers only November 2020 through November 2021 inclusive UTC. It skips 32 bars, uses $2,000 of $10,000 per open-to-close trade and charges one adverse tick per fill. Fees per side are 1 bp for AAPL, 0.35 bp for EURUSD and 10 bp for Binance BTCUSDT and ETHUSDT spot. Ticks are 0.00001 on EURUSD and 0.01 elsewhere. Dukascopy bid bars omit the ask spread. Shorts are hypothetical. Borrow, funding, impact and capacity remain unverified. The fixed universe offers no survivorship control.

Passes require at least 30 trades, positive net results in two or more of three consecutive bar blocks and positive net after removing the largest winning trade. Within each market and side, take the first four qualifying paths at most per vote polarity pattern, requiring at least 12% of bars to differ from every retained schedule. No sorting by performance or parameter fitting to returns occurred.

## Results

Population net is the median across all rules. Subsequent performance columns are separate medians among retained rules. Net covers the evaluated period, drawdown uses closing equity and profit factor uses net trades. Sharpe includes inactive days at zero cash yield, annualized at 365 for crypto and 252 otherwise. Cash includes unavailable opens.

|Market|Population net|Passed|Kept|Kept net|Sharpe|Max DD|Trades|PF|Cash|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|AAPL long|1.32%|7,492,780|512|2.23%|0.89|1.96%|106|1.24|134|
|AAPL short|−2.78%|225,505|512|1.26%|0.52|2.28%|104|1.13|136|
|EURUSD long|−0.88%|361,992|512|0.33%|0.44|0.62%|118|1.11|131|
|EURUSD short|0.47%|7,952,618|512|0.73%|0.92|0.59%|118|1.24|131|
|BTCUSDT long|6.90%|7,115,588|512|10.99%|1.07|8.20%|181|1.22|182|
|BTCUSDT short|−21.46%|13,608|457|4.39%|0.44|9.27%|174|1.08|189|
|ETHUSDT long|19.14%|11,081,564|512|20.01%|1.40|8.45%|180|1.31|183|
|ETHUSDT short|−33.80%|1,344|215|7.27%|0.60|9.60%|154|1.12|209|

## Probability diagnostics and audit

The screen reused [[Round 03 probability forecasts]] without gating trades. The model still uses 45 lagged inputs. Each schedule averages diagnostics over its own eligible trade dates after 30 matured observations. Across the same 1,049 instrument sessions, both directions combined gave Brier 0.251269 versus historical 0.251184 and log loss 0.695924 versus 0.695688. Lower is better. The 100 million evaluations add no new forecast observations.

The audit checked every ID, eligibility flag and score coverage, then replayed every retained path plus 128 systematic checks per market and side through the native engine. It verified costs through net P&L, group limits, schedule distances and forecast aggregation. All 26 engine, parameter and session forecast tests passed. See market_data/seed_04/summary.csv and review.csv. The extreme long and short pass-rate gaps make market direction a plausible explanation. Follow [[Edge validation]] to register exposure-matched comparisons and selection-aware tests before inferring an edge.
