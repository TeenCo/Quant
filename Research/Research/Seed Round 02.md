# Seed Round 02 · BTC and ETH daily research

The search evaluated 1,024,000 distinct parameter configurations in each of five rolling training windows. This means 5,120,000 training scores. Correlated parameters and identical trades can occur. Only the monthly selections reached forward evaluation.

## Forward results

July through November 2021. Medians over five seeds, with each metric aggregated independently. Net return covers five months. Sharpe is annualized with 365 daily observations, zero cash yield and inactive days included. Drawdown uses closing equity. Profit factor uses net trades. Cash counts monthly abstentions out of 25, and passes count seeds beating the passive hurdle out of five.

|Market|Side|Search|Net|Sharpe|Max DD|Trades|PF|Cash|Passes|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
|BTCUSDT|long|guided|2.15%|0.67|3.76%|31|1.18|0|0|
|BTCUSDT|long|random|6.80%|1.84|2.92%|41|1.48|0|0|
|BTCUSDT|short|guided|-1.28%|-0.32|5.58%|31|0.90|0|0|
|BTCUSDT|short|random|1.67%|0.47|5.80%|39|1.13|0|2|
|ETHUSDT|long|guided|2.71%|0.60|4.56%|55|1.11|0|0|
|ETHUSDT|long|random|4.67%|1.06|6.49%|56|1.23|0|0|
|ETHUSDT|short|guided|-2.22%|-0.72|4.92%|43|0.82|0|0|
|ETHUSDT|short|random|-5.52%|-1.69|7.76%|46|0.62|0|0|

## Robustness and opportunity cost

Stress tests hold the selected orders fixed. A doubled fee is 20 bp per side with the same one-tick slippage. Removing the best trade subtracts the largest positive net trade independently from each path. The hurdle is 0.50 percentage points above the strongest of cash, the same-direction instrument hold, long SPY and, for shorts, short SPY. At least three seeds must clear it.

|Market|Side|Arm|Profitable seeds|Range of net returns|Double fees|Exclude best|Passive hurdle|
|---|---|---|---:|---:|---:|---:|---:|
|BTCUSDT|long|guided|4|-0.61% to 6.18%|0.91%|0.19%|12.95%|
|BTCUSDT|long|random|5|0.08% to 7.36%|5.00%|4.84%|12.95%|
|BTCUSDT|short|guided|0|-2.42% to -0.05%|-2.60%|-2.64%|1.74%|
|BTCUSDT|short|random|3|-3.43% to 2.70%|0.43%|0.11%|1.74%|
|ETHUSDT|long|guided|4|-2.55% to 9.06%|0.31%|0.75%|21.13%|
|ETHUSDT|long|random|4|-1.86% to 7.76%|2.83%|2.72%|21.13%|
|ETHUSDT|short|guided|0|-7.35% to -1.10%|-3.94%|-3.89%|1.74%|
|ETHUSDT|short|random|0|-10.15% to -2.24%|-7.77%|-7.48%|1.74%|

## Selection and evidence

Across the 5,120,000 fold evaluations, 5,072,121 met the trade count and Sharpe requirements and 282,400 also remained profitable after each stress. Each month retained one leader per signal template, giving 256 candidates per market and side. The two search methods started from the same training-ranked pool. The random comparison measures second-stage selection, not random draws from the full grid.

Five seeds (52–56) and two arms each proposed 30 candidates per market, side and fold. The guided arm used the neural objectives and adaptive generators. The random arm drew from the original shortlist. The 6,000 proposals and their neighboring probes are separate from the million-configuration count. The executor could select cash.

The 40 aligned paths produced White p = 0.5664, SPA p = 0.6852, CSCV overfitting estimate 67.14% and minimum BY-adjusted q = 1.0000 against cash. Resampling used 4,999 stationary bootstrap replicates, mean block length five and eight CSCV blocks. These diagnostics condition on selected forward paths. They cannot correct all earlier experiments or provide independent confirmation of the original screen. The 153-day window cannot meet the separate 200-trade target.


## Design and verification

Registered before scoring in market_data/seed_round_02/registration.json. This follows [[Pre-seed engine validation]], [[Strategy parameter reference]], [[Strategy engine development]] and [[Selection-aware inference for strategy search]]. The daily universe is Binance spot BTCUSDT and ETHUSDT, both directions, on UTC opening dates November 2020 through November 2021 inclusive. The existing prepared daily inputs were checksum checked. No newer depth, external releases, orders or capital were used. AAPL and EURUSD were excluded given prior coverage findings. Short exposure is hypothetical and excludes borrow or financing. Sparse closes, unobserved latency, point-in-time receipt and market impact limit execution claims. Keep local observations private.

The grid crosses eight signal families with four windows (5, 10, 20, 40), four filters (raw, EMA, median, Kalman), two thresholds, five holding limits (2, 3, 5, 8, 12 bars), trailing on/off, ten stops (50–500 bp) and ten targets (100–1,000 bp). The families are momentum, reversal, moving-average crossover, acceleration, relative value, standardized log ratio, RSI and momentum confirmed by the other market at a one-bar delay. Four market/side groups × 256 templates × 1,000 execution variants give 1,024,000 distinct specifications. Overlapping signals and identical realized trades are possible.

For each forward month, train on the preceding eight months with 50 warmup bars. Prefer settings with at least 20 trades, defined Sharpe, positive net after removing the best trade and positive net at double fees. Next prefer sample-eligible settings. Rank within tiers by Sharpe minus four times fractional drawdown plus 0.25 times consistency, breaking ties on net return and then index. Keep one per template. Both arms use only that month's shortlist. Seeds 52 through 56 each have 30 proposals per arm. Later decisions use the existing V5 gates and no position crosses the fold boundary. Each path starts at 10,000 and uses fixed 2,000 entry notional, 10 bp fees and one adverse tick per fill.

The audit verified all 5,120 shortlist entries, compared 320 compact records against detailed calculations, checked all 6,000 proposal records and replayed all 200 monthly choices into 40 continuous paths. All 40 regression tests passed. No monthly choice was cash. Among 100 guided choices, 42 were originally proposed randomly. Random search had higher median net return in three of four market/side comparisons. BTC long random returned 6.80% versus 12.45% for the same-sized passive BTC position. BTC short random seeds 53 and 54 cleared the 1.74% passive hurdle. No group reached three passing seeds.

No new strategy is promoted. The same development months have already been inspected. PBO describes the selected paths, not the probability that a specific trade will lose. Review exposure and repeated signal patterns before changing the supervisor. Retain the registered decision gates. Workspace scripts and artifact locations are indexed in ENGINE.md.
