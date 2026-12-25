# Daily engine diagnosis · November 2020 through November 2021

Archived version 2 results. The runner now executes [version 3](Research/Research/Strategy%20engine%20development.md). The instructions below describe the historical version only.

The guided search has no established advantage. Apple is the strongest candidate for further investigation. Only two distinct Apple breakout rules account for all five guided runs. None of these comparisons establishes an independent trading edge.

## Forward results

Each cell is a median across five seeds. The metrics in a row can come from different seeds. Drawdown is peak to trough at bar closes, expressed as a positive loss. Trade counts are completed round trips per run. PF uses net trades. Sharpe is annualized with zero cash yield and includes inactive sessions.

|Market|Search|Net|Sharpe|Max drawdown|Trades (range)|PF|Profitable seeds|
|---|---|---:|---:|---:|---:|---:|---:|
|BTCUSDT|Guided|−5.22%|−0.87|9.47%|153|0.882|0/5|
|BTCUSDT|Random|−5.57%|−0.94|9.45%|153|0.874|0/5|
|ETHUSDT|Guided|2.23%|0.40|8.56%|153|1.043|4/5|
|ETHUSDT|Random|2.31%|0.42|6.17%|153|1.044|4/5|
|EURUSD|Guided|−1.15%|−5.08|1.15%|25 (18–100)|0.202|0/5|
|EURUSD|Random|−1.41%|−4.91|1.41%|27 (17–100)|0.196|0/5|
|AAPL|Guided|1.54%|2.23|0.99%|23 (21–23)|2.203|5/5|
|AAPL|Random|0.01%|0.03|2.00%|26 (22–94)|1.005|3/5|

## Why performance changed

The [execution protocol](Research/Research/Execution%20cost%20validation%20protocol.md) motivates separating gross performance, fees and adverse fills. Amounts below are median quote-currency units on 10,000 initial capital for guided runs. Gross uses the same units as actual entry. Removing the best trade is a concentration diagnostic, with all other positions unchanged.

|Market|Training Sharpe|Validation gross|Fees|Two ticks per round trip, total|Net per trade|Net without best trade|
|---|---:|---:|---:|---:|---:|---:|
|BTCUSDT|1.82|0.92%|613.15|0.13|−3.41|−6.97%|
|ETHUSDT|1.96|8.38%|613.72|1.96|1.46|−0.05%|
|EURUSD|−3.79|−0.15%|99.97|0.86|−4.61|−1.26%|
|AAPL|−0.79|2.52%|92.26|6.23|6.68|1.03%|

- **BTCUSDT.** Guided median training return was +16.22%. All selected moving averages traded every validation day. Median net short P&L was −764 versus +242 long. Even the small gross gain could not cover turnover.
- **ETHUSDT.** Guided training return was +23.27%. Median net long P&L of +820 offset −597 short. The remaining profit was sensitive to the largest win. Random search had slightly higher median Sharpe and lower median drawdown, though its worst drawdown reached 12.83%.
- **EURUSD.** Both searches lost before fees at the median. Ten basis points per side is an inherited assumption that dominates this comparison. Bid-only prices cannot establish executable buys. Two guided and one random selection fell below 20 validation trades. Keep them visible to avoid filtering on later outcomes.
- **AAPL.** The guided search repeated a six-bar unbuffered breakout three times and a three-bar breakout with a 45 bp buffer twice. Median training return was −0.62%. The engine selects the highest eligible profit even if it is negative. Median forward long and short P&L were +183 and −30. A no-trade baseline would have beaten the median training winner on AAPL and EURUSD. Any new abstention rule requires separate validation.

## How much evidence is there?

Following [Edge validation](Research/Research/Edge%20validation.md) and [Statistics](Research/Mathematics/Statistics.md), count repeated trials and retain dependence across dates and seeds. The 1,600 trials represent 1,146 distinct market/rule combinations. Five seeds share one history. The search objective remained net return. The other metrics diagnose the selected rules. Daily Sharpe uses sample volatility and conventional square-root scaling (365 crypto, 252 otherwise). Serial dependence and five months of validation limit its interpretation.

These are **mean** guided minus random returns in percentage points, paired by seed and session. Circular block resampling used 5,000 draws for each width and the same dates for both arms and all seeds. The 95% percentile intervals condition on the chosen rules. They omit search uncertainty and multiple-testing adjustment.

|Market|Guided wins|Mean difference|5-session interval|10-session interval|
|---|---:|---:|---:|---:|
|BTCUSDT|3/5|−0.12|−1.77 to 1.47|−1.82 to 1.54|
|ETHUSDT|2/5|+0.96|−3.43 to 5.11|−2.66 to 4.35|
|EURUSD|3/5|+0.20|+0.08 to +0.33|+0.09 to +0.32|
|AAPL|5/5|+1.59|−0.48 to 4.03|−0.43 to 3.97|

Only EURUSD shows a consistently positive mean difference under this resampling. Every EURUSD selection lost money. For AAPL the paired interval includes zero despite five seed wins.

## Reproduction and data audit

Use the interpreter in [ENGINE.md](ENGINE.md). Run `rtk proxy $python prototype_check.py` followed by `rtk proxy $python development_diagnostics.py`. See [summary](market_data/development_202011_202111/summary.csv), [per-run metrics](market_data/development_202011_202111/diagnostics.csv), [paired estimates](market_data/development_202011_202111/paired.csv) and [daily ledger](market_data/development_202011_202111/daily.csv). Existing compatible trials resume.

Only complete session intervals inside November 2020 through November 2021 UTC enter the benchmark. Assign by UTC opening date. Train through June 2021 with 50 warmup bars, then validate July through November with 50 prior bars for indicators and reset equity. The June 30 FX session closes July 1 before the first validation session opens. Each arm searches 40 rules for seeds 42–46. Trade 20% of initial capital from next open to same-bar close. Buy one tick above and sell one tick below the reference, with fees on both fills. Local minute closes support modeling ticks of 0.01 for AAPL and both crypto pairs and 0.00001 for EURUSD. Historical venue rules were not independently certified.

The [data notes](HISTORY.md) describe Binance spot, Dukascopy bid quotes and Findra Apple bars (pitrading in this window). The validation audit checked scheduled first and last minutes against local minute bars. Partial means at least one scheduled minute was absent.

|Market|Partial sessions|Missing minutes / scheduled|Blocked entries|Missing last minute|
|---|---:|---:|---:|---:|
|Each crypto pair|2/153|391/220,320|0|0|
|EURUSD|107/108|1,779/155,520|8|1|
|AAPL|105/106|1,050/41,160|12|2|

The engine uses the last available close. On the September 21 AAPL session each run booked −0.93 with a missing final minute. The other affected Apple session had no trades. On the EURUSD session opening September 5 UTC six runs booked −5.33 each under that condition. These prices remain execution proxies. Missing interior minutes can also alter breakout ranges. Nominal timestamps give no receipt-time guarantee. One tick does not cover unmeasured spread, impact, borrow or funding. Short positions on spot and fractional quantities are hypothetical. Before relying on the ranking, validate executable prices, short availability and fees within the permitted window. Reusing these dates for further development makes this comparison exploratory.
