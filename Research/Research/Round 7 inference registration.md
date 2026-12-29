# Round 7 inference registration

Version 1 applies prospectively to the next Round 7 single-instrument screen. This is a local methods registration after exploratory use of the same dates in [[Seed Round 06]] and [[Round 7 reduction]]. It cannot establish independent confirmation or account for all prior search. No live trading, ranking, tuning, winner selection or launch is authorized by this record.

## Scope and ledger

Use the corrected [[Round 7 interruption audit]] grid with ETHUSDT_15m_v2, 437 features and the [[Round 7 gap reconciliation]] clocks. Use AAPL regular sessions, Binance BTCUSDT and ETHUSDT spot and two-sided EURUSD, on 15m, 30m, 1h, 4h, daily and weekly except blocked weekly FX. Retain the 101 Apple quarantines. Never add 1m or 5m. All 395 UTC dates from 2020-11-01 through 2021-11-30 inclusive are development data.

Before the first replay freeze a separate run manifest with this registration digest, complete ordered policy generator and parameters, seeds, family IDs, all planned rule × cell IDs, shard ranges, expected counts, input and executable hashes, resource budget and stop conditions. The 37-state example and diagnostic probes do not define the run budget. No adaptive proposals or outcome-dependent stopping. No interim decisions. Failure or missing shards invalidate family inference until reconciled. Resume identical checkpoints only. Changes require a new version with rationale and retained history.

One family includes every planned Round 7 rule × cell × three benchmark contrasts across all shards, regardless of earlier gates. Include all planned variants, even reruns with different settings. No resetting by instrument, timeframe, probe family or batch. Exact duplicate contrast vectors may share computation with a reversible ID map. Never collapse approximate groups or divide the trial count by a participation ratio. Unplanned extensions are exploratory and cannot inherit this registration.

## Paired benchmarks

Use $10,000 per account and the frozen neural probabilistic forecasts, dynamic sizing, venue permissions, risk limits, exits and four-bar cap from [[Sequential screening engine]]. One adverse tick at every buy and sale including liquidation and stress. AAPL and crypto tick 0.01, EURUSD 0.00001. Per-side fees 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Use actual FX sides and no extra spread elsewhere. No dividends, funding, interest or borrow income. No uncovered equity or spot shorts.

1. Cash earns zero throughout.
2. Passive long in the same cell. Buy once at the first eligible executable open, sell at the last executable close inside the window. Size down to the legal lot within $2,000 including entry costs. Use the same price basis, lot and minimum checks, costs and mark convention. Leave residual cash idle. No rebalancing, stops or forecast sizing. Exposure and holding periods differ. Missing or invalid fills block comparison. This is a long opportunity-cost reference even for FX.
3. Run the identical signed schedule through the existing fixed sizing mode with the same risk and execution gates. Actual fills may diverge. This comparison measures the incremental effect of sizing. Frequency and capped modes are descriptive only.

SPY lacks full-window coverage per [[Round 7 parameter catalogue]]. No splicing or partial-window substitution. The older passive gate belongs to a different experiment.

Use end-of-day marked equity divided by previous end-of-day equity minus one, starting at initial capital. Assign bar ends to the UTC date of end minus one second. Carry last marks across closed days, keep cash and zero days and reconcile compounded returns to ledger net. Never impute missing expected marks. For each contrast use strategy minus benchmark daily simple returns. Test the one-sided null that mean daily excess is at most zero. Also report full-window compounded account return differences. Require a strictly positive compounded difference against each benchmark for a favorable diagnostic. No secondary metric can rescue a failed contrast.

## Synchronized circular block bootstrap

The primary length is 14 calendar days to retain two weekly cycles and multi-day holds. Fixed sensitivities are 7 and 28 days. These are design choices, not estimates of optimal dependence length. For each length L generate 9,999 rows of ceil(395/L) independent uniform starts from 0 through 394 using NumPy PCG64 seeded with 707000 + L. Expand consecutive days modulo 395, concatenate and truncate to 395. Use the identical row for every cell, policy, control and shard. Wrap indices only inside the window. Resample paired daily outcomes without refitting forecasts or simulating trades across artificial joins. The estimand is conditional on the realized fitted paths.

For each eligible contrast center the vector by its observed mean. For each complete block and the final remainder compute the population variance of circular sums over all 395 starts. The bootstrap standard error is the square root of the sum of those variances over the drawn block lengths divided by 395. Use this same denominator for observed mean and centered resampled means. Zero or nonfinite scale blocks the contrast. This fixed-scale procedure assumes sufficiently stable dependence within the window. Regime shifts, weekly alignment, longer memory and reused data limit interpretation.

## Multiplicity and reporting

Use a one-sided single-step maximum standardized statistic at familywise alpha 0.05. Within each length reduce centered statistics by replicate-wise maximum over the entire eligible family, including negative observed effects and all benchmark contrasts. Merge shard maxima by replicate ID before any adjusted result. Compute adjusted p as (1 + number of maxima greater than or equal to the observed statistic) / 10,000. No independent shard tests. If the full reduction is infeasible, report descriptive results only. The control is approximate under the joint bootstrap assumptions in [[Statistical inference for trading]].

Require at least 30 strategy trades, 30 nonzero strategy days and positive variance, complete benchmark inputs and finite positive scales. Sparse, all-cash, unavailable and degenerate contrasts retain ledger slots with adjusted p set to one and explicit reasons. Include computable flagged paths in the maxima. Any flagged strategy or noncash benchmark, unresolved permissions or failed quality audit prevents favorable interpretation. Invalid exits or broken accounting stop the audit. Never remove suspect dates or trades from the primary panel.

Require all three contrasts to meet adjusted p ≤ 0.05 at all three lengths and the economic checks above for a favorable screening diagnostic. Sensitivities can only veto. No alpha recycling, separate favorable claims for sensitivities or performance-based retention. Preserve all IDs, statuses, review causes, input hashes, maxima and adjusted results privately. Report coverage, net, Sharpe, drawdown, trade count, profit factor, cash decisions, fees and tick costs. This protocol alone cannot validate an edge. See [[Overfitting controls]] and [[Edge validation]].
