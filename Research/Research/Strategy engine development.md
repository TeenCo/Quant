# Strategy engine development

## Initial screening mandate

[[Seed Round 06]] completed on 2026-12-26. The pre-launch statements below describe earlier checkpoints. The 192 retained paths are unvalidated hypotheses. Of those, 160 require trade-level review.

[[Batch replay efficiency]] records the opt-in compiled replay and its capacity tests. Share causal forecasts only across entry rules with identical forecast inputs. Run risk and execution separately for each schedule. Benchmark IDs have no research standing. Round 6 remains unstarted.

[[Round 6 readiness]] supersedes the earlier seven-series coverage warning. Six series regained eligible origins. Weekly EURUSD remains blocked. The new default sequential inputs use checked bars and dated order-size scenarios. The fixed benchmark did not start Round 6 or change signals, sizing multipliers, limits or exits.

[[Sequential screening engine]] implements the eight pre-Round 6 changes as an opt-in replay. Fifty tests and a bounded integration check passed. Seven series lack any eligible origins under the clean-history rule. Resolve coverage before interpreting results. Round 6 remains unstarted.

[[Pre Round 6 review]] retires 1m and 5m. Active frames are 15m, 30m, 1h, 4h, 1d and 1w. Round 6 has not launched. Preserve the aggregate Seed 5 results as historical evidence.

[[Seed Round 05]] uses neural probabilities for bounded sizing across eight timeframes. The fixed screen covered 100 billion configurations and retained 747 examples. The earlier saved screens remain separate.

[[Seed Round 04]] completed the fixed 100 million evaluation screen. All 3,744 retained hypotheses include probability diagnostics. No changes to the earlier archives or trading decisions.

[[Round 03 probability forecasts]] adds session-level probabilities to [[Round 03 screening]]. Forecasts remain diagnostic. The pooled neural losses were slightly higher than the historical baseline.

User clarification on 2026-12-26 supersedes earlier optimization plans. Stop performance optimization. Preserve a collection of distinct, partially promising strategies for later tests of statistical edge. Do not tune rules, parameters, rewards or selection thresholds to maximize development-period performance or choose a single winner. Treat Sharpe, drawdown, trade count, profit factor and net return as descriptive evidence. Prior rankings and passive hurdles do not decide which hypotheses merit later study. No edge is established by this screen.

Use only November 2020 through November 2021 inclusive UTC and one adverse tick at both entry and exit. Preserve the saved AAPL and ETH candidates. The existing code still contains optimization routines. Keep them idle. [[Round 03 screening]] completed with 903 retained hypotheses. Earlier pending statuses are historical.

Prior review in [[Neural supervisor diagnosis after Seed Round 02]]. The experimental reward was unused in Round 3.

Latest status in [[Seed Round 02]]. The registered million-configuration round is complete. No group cleared the passive performance gate. Earlier pending statuses below refer to the dates of those entries.

Read [[Pre-seed engine validation]] for V5 implementation status, updated native benchmarks, data-quality findings and outstanding evidence. The V3 and V4 results below remain historical. No Seed Round 2 search was run.

For the opt-in V4 path, use [[Strategy parameter reference]]. It records supported parameters, as-of inputs, execution assumptions, validation limits and test coverage. Seed Round 2 remains pending.

Start every engine task here and at [[index]]. Update this record when behavior changes. Record the evidence and any failed checks in [[log]], keep [[Plan]] current and append the milestone to the workspace progress file. Preserve private observations and checkpoints outside this vault.

## Decisions for version 3

The development period starts on November 1, 2020 and ends at the exclusive UTC boundary of December 1, 2021. No warmup, parameter probe or cost stress can use observations outside this window. The same dates were already examined in version 2. Treat subsequent results as exploratory under [[Overfitting controls]] and [[Edge validation]].

1. **Cash.** Each search can abstain. A candidate needs 20 trades, five complete 20-bar periods, defined return volatility, positive net P&L, a positive score and positive net P&L after removing its best trade. A failed gate is recorded in SQLite. A cash decision earns zero and incurs no fills. No signal in a selected rule is a separate outcome.
2. **Ranking.** Rank passing candidates by the training score below. Both search arms use the same decision rule. The neural network learns score, drawdown with sign reversed, per-bar Sharpe and the share of absolute net P&L earned by winning trades. It trains on sample-eligible candidates including losers. After the first random batch, each objective proposes two unseen settings and two additional draws are random. With fewer than two eligible examples the batch stays random.
3. **Costs.** Every buy adds one tick and every sell subtracts one tick. Units equal 2,000 divided by the slipped entry for a 10,000 account. Apply fees to each filled notional. These per-side research assumptions have no broker calibration. BTCUSDT and ETHUSDT use 10 bp and a 0.01 tick, EURUSD uses 0.35 bp and a 0.00001 tick, AAPL uses 1 bp and a 0.01 tick. Double-fee stress subtracts the same fees again on frozen trades, preserving both ticks. See [[Execution cost validation protocol]] and [[Execution costs and market impact]].
4. **Direction.** Long-only and short-only searches have separate training, checkpoints and capital. Each suppresses opposite signals. Do not combine their returns as one account. The optional two-sided engine mode remains available for diagnostics.
5. **Rolling evaluation.** Under [[ML validation]], select on eight trailing calendar months, advancing one month each time. Validate July through November 2021 separately. The first fold trains November through June and the last trains March through October. Assign by UTC opening time. Reject overlapping training exits. The 50 prior bars initialize indicators. Signals use prior closes, enter on the next available scheduled bar open and close within that bar. Skip unavailable opens and flagged gaps. No trade spans a fold. Refit from scratch each fold. Previously observed months become eligible for later training. Validation never updates that fold's model.
6. **Robustness.** Penalize reliance on the largest net winner and fragile neighboring parameters. Move one parameter at a time by one period or five buffer basis points within the rule grid. Each neighbor is scored on the same training dates, side and costs. Its result contributes to stability but cannot win unless independently proposed. Count neighbor probes separately because adjacent settings recur.

## Score and interpretation

For per-bar net Sharpe S, maximum fractional drawdown D, completed trades N, net winning P&L W and absolute net losing P&L L, let Q = W/(W+L). Q is PF/(1+PF) for finite profit factor and equals one with wins and no losses. Use zero with no activity. C is largest win divided by W, or one if W is zero. R is the proportion of valid adjacent grid settings meeting the sample criteria and earning positive net profit.

    score = tanh(10 S) + 2 Q − 1 + 0.25 min(N / 100, 1) − 4 D − C − 0.5 (1 − R)

The weights are explicit design choices. The capped count term limits rewards for churn. No coefficient was fitted to forward outcomes. Selection uses per-bar Sharpe to avoid assuming an annual frequency. Reported daily Sharpe uses sample volatility, zero cash yield, inactive days and square-root scaling by 365 for crypto or 252 otherwise. See [[Mathematics/Statistics]] for dependence limitations. Profit factor is W/L. Undefined ratios are blank. Closing equity drawdown misses intraday excursions.

## Data and execution limits

Use the local in-sample daily candles described in the workspace HISTORY.md. Binance spot pairs, Dukascopy EURUSD bid quotes and Findra AAPL bars are a fixed four-symbol sample. There is no survivorship control. Scheduled timestamps do not verify receipt time. Missing interior minutes can alter signals and last-observed closes can be stale. Historical tick schedules, spread, queueing, capacity, short availability, borrow, funding and fractional fills are unverified. Keep outputs local. No redistribution rights are assumed.

## Reproduction

### Frozen strategies and seed round 01

The workspace archive at `market_data/saved_strategies/v3_AAPL_ETH_long` preserves the original AAPL and ETHUSDT long strategies from both arms for seeds 42–46. These are rolling decisions. The archive includes 100 monthly choices, 20 continuous paths, 50 SQLite snapshots, source copies and documentation. Verify the 64 file hashes in sha256.json before revisiting. The archive contains no standalone fixed parameter recommendation.

Round 01 uses separate checkpoints under `market_data/seed_round_01`. Five fresh seeds (47–51) propose 100 distinct settings per arm, direction, instrument and fold. The proposal grid still contains 396 moving-average pairs and 418 breakout settings. The scoring, costs, permitted dates and one-tick-per-fill requirement remain unchanged. The earlier saved selections are excluded from model initialization. The same parameter settings can recur naturally.

Follow [[Overfitting controls]] when reading this experiment. Compare the first 40 proposals with the full 100 on each identical search path to count selection changes. The first 40 are a paired training comparison. Changes in performance relative to the archived run also reflect changed seeds. Neither comparison supplies independent market observations. Use seed_round.py then seed_coverage.py as described in ENGINE.md.

### Original benchmark

Run prototype_check.py from the workspace root with the interpreter in ENGINE.md. walk_forward.py writes fold decisions, daily records and isolated SQLite checkpoints. audit_walk.py reconciles selections and costs and reconstructs continuous five-month equity using fixed notional. The private output folder is market_data/walk_forward_v3. Run test_engine and test_timeframes with unittest. See [[Research workflow]] before changing thresholds or interpreting repeated runs.

## 2026-12-25T22:53:12.769342+00:00 · Rolling benchmark

Four symbols × two directions × five months × five seeds (42–46) × two search arms × 40 proposals gave 16,000 trials. The 57,507 adjacent probes include repeated settings. Of 400 monthly decisions, 157 stayed in cash. All 14 tests passed. The audit matched each choice to its stored trials and reconciled monthly returns and trades to daily fills.

Entries are medians over five continuous July–November paths. Ratios exclude undefined values. The defined column counts seeds with a defined Sharpe and profit factor here. Cash counts monthly abstentions out of 25. Stress is net return with double fees on the same trades. No best removes each path’s biggest winner.

|Market|Side|Search|Net|Sharpe|Max DD|Trades|PF|Defined|Cash|Stress|No best|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|AAPL|long|guided|3.22%|2.43|1.44%|69|1.64|5|0|2.94%|2.54%|
|AAPL|long|random|2.71%|2.10|1.45%|70|1.54|5|0|2.43%|2.04%|
|AAPL|short|guided|-1.01%|-2.28|1.01%|13|0.35|4|17|-1.06%|-1.35%|
|AAPL|short|random|-1.34%|-2.20|1.41%|13|0.39|5|14|-1.40%|-1.68%|
|BTCUSDT|long|guided|0.70%|0.27|3.90%|55|1.05|5|7|-1.50%|-0.79%|
|BTCUSDT|long|random|-0.35%|-0.07|3.98%|54|0.98|5|5|-2.47%|-1.84%|
|BTCUSDT|short|guided|0.00%|-1.86|0.00%|0|0.57|1|24|0.00%|0.00%|
|BTCUSDT|short|random|-3.73%|-1.72|5.92%|27|0.59|5|20|-4.81%|-4.60%|
|ETHUSDT|long|guided|7.03%|1.41|5.00%|102|1.24|5|0|2.86%|4.75%|
|ETHUSDT|long|random|8.78%|1.74|3.89%|102|1.32|5|0|4.60%|6.50%|
|ETHUSDT|short|guided|0.00%|—|0.00%|0|—|0|25|0.00%|0.00%|
|ETHUSDT|short|random|0.00%|—|0.00%|0|—|0|25|0.00%|0.00%|
|EURUSD|long|guided|-0.29%|-1.69|0.34%|27|0.51|5|8|-0.32%|-0.39%|
|EURUSD|long|random|-0.26%|-1.89|0.31%|19|0.37|5|12|-0.29%|-0.37%|
|EURUSD|short|guided|0.37%|0.96|0.29%|72|1.21|5|0|0.26%|0.17%|
|EURUSD|short|random|0.34%|0.88|0.30%|72|1.20|5|0|0.24%|0.14%|

AAPL guided longs had the highest median Sharpe. ETH random longs had the highest median net gain. BTC guided longs turned negative under either stress. Only one guided BTC short path traded, so its ratios describe that path alone. All ETH short decisions stayed in cash. EURUSD shorts were profitable under the fee assumptions, but bid-only data leave the actual buy price unresolved.

The earlier experiment already used these dates. Changed fees, direction, training windows and scoring prevent attribution to any one change. Five seeds share one history. This benchmark does not establish neural superiority or tradability. Before changing the score, check the cost assumptions and compare execution proxies for incomplete sessions within the same date limits.

## 2026-12-25T23:12:11.382660+00:00 · Seed round 01 results

All 400 monthly decisions reconciled to 200 checkpoint files. Of 40,000 proposals, 9,252 passed selection gates. The search covered 779 of 814 grid settings across all searches, with 145,529 additional neighbor probes. The extra 60 candidates changed 164 decisions relative to the same seeds at 40 candidates. Of those, 20 replaced cash and 144 replaced another rule. Cash remained in 144 decisions. A changed rule does not establish improved forward performance.

Median continuous July–November results over five seeds. Ratios omit undefined paths. Defined gives the number with both ratios available. Cash is out of 25 monthly choices. Stress doubles fees on frozen fills.

|Market|Side|Search|Net|Sharpe|Max DD|Trades|PF|Defined|Cash|Stress|No best|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|AAPL|long|guided|3.25%|2.46|1.44%|69|1.66|5|0|2.97%|2.58%|
|AAPL|long|random|2.71%|2.10|1.46%|68|1.54|5|0|2.43%|2.04%|
|AAPL|short|guided|-1.41%|-2.36|1.41%|14|0.35|5|10|-1.47%|-1.76%|
|AAPL|short|random|-1.55%|-2.57|1.57%|15|0.33|5|14|-1.61%|-1.90%|
|BTCUSDT|long|guided|1.86%|0.60|3.90%|56|1.13|5|5|-0.38%|0.37%|
|BTCUSDT|long|random|1.29%|0.44|4.10%|55|1.09|5|5|-0.91%|-0.20%|
|BTCUSDT|short|guided|0.00%|-0.72|0.00%|0|0.79|2|23|0.00%|0.00%|
|BTCUSDT|short|random|-3.73%|-1.72|5.92%|27|0.59|5|20|-4.81%|-4.60%|
|ETHUSDT|long|guided|7.15%|1.44|3.94%|99|1.28|5|0|3.25%|4.87%|
|ETHUSDT|long|random|1.41%|0.35|5.94%|84|1.06|5|0|-1.95%|-0.87%|
|ETHUSDT|short|guided|0.00%|—|0.00%|0|—|0|25|0.00%|0.00%|
|ETHUSDT|short|random|0.00%|—|0.00%|0|—|0|25|0.00%|0.00%|
|EURUSD|long|guided|-0.38%|-1.70|0.46%|26|0.52|5|6|-0.41%|-0.51%|
|EURUSD|long|random|-0.32%|-2.45|0.32%|20|0.35|5|11|-0.35%|-0.38%|
|EURUSD|short|guided|0.33%|0.87|0.29%|72|1.19|5|0|0.23%|0.14%|
|EURUSD|short|random|0.36%|0.89|0.32%|73|1.19|5|0|0.25%|0.16%|

AAPL and ETHUSDT guided longs remained profitable under both stresses. BTCUSDT guided longs lost money at double fees. EURUSD shorts survived both stresses but bid-only data leave the executable spread unresolved. ETHUSDT shorts stayed in cash. The two traded guided BTCUSDT short paths lost money. Search seeds share history, and ETHUSDT random results changed substantially from the earlier round. Treat comparisons as exploratory under [[Overfitting controls]].

## 2026-12-25T23:31:06.193901+00:00 · Rust port and training throughput

The Rust crate in engine_rs ports daily signals, execution, eligibility, scoring, neural training, random search, abstention and monthly forward testing. The workspace engine_rs/README.md lists commands. Python still prepares checked daily inputs and initial random streams. Rust produces CSV ledgers in fresh directories. Preserve the Python SQLite workflow for resumable trials and stored weights. The original AAPL and ETHUSDT archive remains separate.

Following [[Performance]] and [[Profiling vectorization and chunking]], test correctness independently from throughput. Five Rust tests and strict Clippy passed. Two release replays took 63.927 and 96.903 seconds. All 16 CSVs were byte-identical across builds. The verifier compared every proposed rule against its Python calculation. All checked metrics, 400 monthly choices, 10,400 daily records and 80 complete paths matched at absolute tolerance 1e-9 and relative tolerance 1e-10. Of 40,000 proposals, 32 positions differed in September 2021 guided short searches for seed 49 (28 AAPL, 4 EURUSD). Exact neural sequence equivalence remains unresolved. The seed round 01 table above gives the reproduced net returns, Sharpe, maximum drawdown, trades, profit factors, cash decisions and cost stresses.

Separate training-only screen. Require a moving average and a breakout to agree on the side. The 165,528 parameter pairs produce 331,056 directional configurations across 20 market and training-window combinations. Each run evaluated 6,621,120 paths on four market threads. Three runs took 12.449, 23.432 and 16.586 seconds including input and summary output. Median throughput was about 399,000 evaluations per second on this machine. System load varied. No Python speedup ratio was measured. All eight summary and sample files agreed across runs. All 800 sampled comparisons matched Python. Streaming eligible metrics took 18.582 seconds including the sweep.

Of 475,926 sample-eligible rows, ETHUSDT contributed 455,485, BTCUSDT 19,768, AAPL 356 and EURUSD 317. The minimum-trade gate strongly changes the composition of this screen. These rows overlap across parameters and training dates. No forward winners were chosen. Before selecting any pair, specify combined-rule neighborhood and multiplicity controls under [[Overfitting controls]]. Keep the existing date and slippage limits.


## 2026-12-26T00:32:38.873763+01:00 Passive benchmark verification

Passing groups out of 16 each in seed_round_01 and walk_forward_v3 respectively were [0, 0]. See market_data/{round}/summary.csv and runs.csv. All 18 tests passed. The new post-selection gate requires at least three of five seeds to gain over 0.50 percentage points more than cash, the same-direction passive position and long SPY. Shorts must also clear short SPY. The margin is a judgment call. Next check exposure-matched returns and missing minutes before reconsidering candidates.

See [[Edge validation]]. Each passive trade uses 20% initial capital over the entire July through November 2021 forward path, including cash days. Each fill costs one adverse tick plus the engine fee. SPY uses AAPL costs of one cent and 1 bp per fill. Crypto costs 10 bp and EURUSD 0.35 bp per fill. SPY uses complete sessions inside each window. The FX window starts after the first US close. Price comparisons omit dividends, financing and borrow. Overnight risk and exposure differ. A failed gate leaves the edge unverified.

Latest guided medians, with cash decisions summed across seeds

|Path|Net|Hold|Long SPY|Sharpe|Drawdown|Trades|PF|Cash|
|---|---|---|---|---|---|---|---|---|
|AAPL long|3.25%|4.28%|1.24%|2.46|1.44%|69|1.66|0|
|ETHUSDT long|7.15%|20.63%|1.24%|1.44|3.94%|99|1.28|0|
|BTCUSDT long|1.86%|12.45%|1.24%|0.60|3.90%|56|1.13|5|
|EURUSD short|0.33%|0.86%|1.10%|0.87|0.29%|72|1.19|0|

[State Street](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) vendor overview reviewed 2026-12-26, grade 1 for the SPY tracking objective. [Yahoo Finance](https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=1625097600&period2=1638316800&interval=1d&events=div) vendor response reviewed 2026-12-26, grade 4 for historical SPY price endpoints. Matched 106 session opens by timestamp to AAPL. Prices lack independent verification. Historical data, routine benchmark, redistribution rights unverified.

## 2026-12-26T14:15:57+01:00 - Rust batch replay

Combined voting and replay in Rust. All 63 tests passed and 525,569 synthetic rows matched the original 24-cell hashes. Equal-mix throughput rose from 2,970 to 11,129 evaluations/s. Larger batches across 23 eligible cells reached 28,669/s. BTC daily sustained 207,335/s. The mixed 200,000/s target remains open. See [[Batch replay efficiency]], ENGINE.md and market_data/pre_seed_06/batch/fused_stress_v1/timing.json. Next profile BTC and ETH 30m and measure parallel shard scaling. No strategy changes or Round 6 launch.

## 2026-12-26T14:29:00+01:00 - Rust venue cap and worker measurements

Rust v2 uses signed masks and checks when a venue cap fixes size. All 64 tests passed. Original 525,569 rows matched. On 23 eligible cells, 1,507,328 synthetic evaluations matched across both worker counts and the archive. Measured 94,018/s including writes and 148,736/s loaded with two workers. BTC daily sustained 278,135/s. The mixed 200,000/s target remains open. See [[Batch replay efficiency]] and market_data/pre_seed_06/batch/workers_20261226_142819.csv. Next reduce archive overhead and test additional physical cores. Round 6 remains paused.

## 2026-12-26T14:38:00+01:00 - Vectorized replay and independent ranges

Target raised to one million mixed individual evaluations/s. Rust v6 with AVX2 and contiguous writes reached 112,157/s including archive writes and 168,874/s loaded. EURUSD daily alone exceeded one million loaded twice. Portfolio throughput fell to 873/s. All 65 tests passed and 1,507,328 rows matched v2 and both worker counts. See [[Batch replay efficiency]], ENGINE.md and market_data/pre_seed_06/batch/workers_20261226_143437.csv. Next benchmark independent ranges on additional hardware. Partitioning was tested locally. No strategy changes or Round 6 launch.

## 2026-12-26T14:46:55.300407+01:00 - Round 6 completed

[[Seed Round 06]] screened 124 fixed policies and cash across 23 eligible cells with three matched sizing controls. All 11,500 replays reconciled. The console-only fix reproduced the original ledger hash. Of 192 distinct passes, 160 require review and 32 had no audit flags. Eight unflagged paths also met the diversity rule. See market_data/seed_06/review.csv, registration.json and ledger.csv. Weekly EURUSD remains blocked. No rankings or tuning. Next investigate flagged trades and pre-register statistical tests accounting for correlated trials.

## 2026-12-26T14:59:43.149011+01:00 - Round 7 parameter inventory

[[Round 7 parameter catalogue]] and round07_catalogue.json agree on 714 named items in 58 families. Checked price and clock inputs support 366 feature candidates, with 71 more requiring local preparation. The other entries cover quality, model outputs, rules, controls, diagnostics and restricted context. Verified local fields and links. Next specify feature timing and invalid-value masks. No reduction or screening run.

## 2026-12-26T15:16:55.731569+01:00 - Round 7 features and input preparation

[[Round 7 feature implementation]] covers 366 features, 65,362,769 finite values at 190,370 eligible opens and reconciled private source inputs for the next 71. See market_data/pre_seed_07/features/coverage.csv, raw_audit.json and ENGINE.md. Four integration and 65 existing regression tests passed. Weekly EURUSD remains blocked. Review assumptions and masks before any reduction. No new rule search, neural training, tuning or strategy replay round.

## 2026-12-26T15:39:35+01:00 - Round 7 reduction

[[Round 7 reduction]] records 437 implemented features including 71 in features07_flow.py. Nine flow and reduction tests passed. For the chosen 37-state definition, projection.json and witness.csv in market_data/pre_seed_07/reduction establish 34,359,738,368 combined histories. The separate probe audit (audit.json and summary.csv) retained 7,951 similarity representatives from 10,104 active paths. Median net -0.259%, Sharpe -0.67, drawdown 0.920%, 369.5 trades, PF 0.871 and 957 cash decisions with one adverse tick per fill plus fees. Review 9,234 flagged paths and the state map before any broader screen. Independence remains unverified. No ranking or trillion run.

## 2026-12-26T18:08:50+01:00 - Round 7 execution review

[[Round 7 reduction]] accounts for all 9,234 original flags. See market_data/pre_seed_07/quality/report.json. Fixed lot compatibility and zero-print execution with quality07.py and replay07.py. Six tests passed including 22,905 signed schedules and revised witnesses. Across 10,100 active paths, zero exit failures and 9,213 paths with data flags. Median net -0.257%, Sharpe -0.669, drawdown 0.917%, 369 trades, PF 0.872 and 957 cash decisions, one adverse tick per fill plus fees. Original forecasts and archives preserved. Next reconcile outstanding feed gaps independently. Broad screen paused.

## 2026-12-26T19:28:35+01:00 - Round 7 source reconciliation

[[Round 7 gap reconciliation]] supersedes the earlier crypto zero-print assumption. Verified 10 transaction-backed quarter-hour corrections recovering 58,525 trades. Compared 139 FX hours and 101 Apple minutes. Apple price bases still differ. Rebuilt 12 neural tapes and 437 features for 23 cells. Use ReconciledReplay07 and market_data/pre_seed_07/reconcile/replay.json. Three tests passed. Across 22,905 diagnostics there were 10,098 active histories, 9,229 with review flags and zero invalid exits. Median net -0.257%, Sharpe -0.663, drawdown 0.917%, 370 trades, PF 0.872 and 957 cash decisions, one adverse tick per fill plus fees. Next review price conventions and market interruptions before any broader screen. No Round 7 launch.

## 2026-12-26T19:36:26+01:00 - Price basis and interruption attribution

[[Round 7 interruption audit]] explains Apple dividend-basis shifts with 0.57 bp median absolute residual over 102,175 minutes. Keep 101 uncertain timestamps quarantined. Confirmed nine Binance interruptions and corrected one ETH 15m false partial. See market_data/pre_seed_07/reconcile/attribution.json. Seven tests passed. Replayed 22,905 diagnostics and matched all 10,098 active histories. Flags cover 7,100 venue, 2,065 source and 64 quote paths. Median net -0.257%, Sharpe -0.663, drawdown 0.917%, 370 trades, PF 0.872 and 957 cash decisions, one adverse tick per fill plus fees. Next review the state map and refresh dependence groups before broader screening. Round 7 paused.


## 2026-12-26T20:20:49+01:00 - Corrected state map and dependence audit

[[Round 7 reduction]] verified 190,360 opens, 35 observed states and 2^35 combined histories. dependence07.py matched all 10,098 active paths. See market_data/pre_seed_07/reconcile/dependence/report.json. 9,010 supported paths yielded 6,866 correlation anchors, 1,088 sparse paths stayed ungrouped. 7,946 nested representatives. No independence claim. All 15 tests passed. Unchanged medians across active diagnostics were net -0.257%, Sharpe -0.663, drawdown 0.917%, 370 trades, PF 0.872 and 957 cash decisions. One adverse tick per fill plus per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Keep 101 Apple timestamps quarantined. Next document cross-cell dependence handling and benchmarks before evaluation. Round 7 paused.


## 2026-12-26T20:24:20+01:00 - Cross-cell dependence

[[Round 7 reduction]] examined 36,792,116 cross-cell pairs on 395 corrected UTC days. No full-window absolute correlation reached 0.90. Pooled participation ratio 8.03 versus 33.27 with cross blocks zeroed, 7.97 excluding flagged dates. Sparse paths remain outside the test. See market_data/pre_seed_07/reconcile/dependence/cross_cell/report.json and cross_cell07.py. All 13 tests passed. No new trades or performance estimates. Next pre-register benchmarks, synchronized block inference and selection controls. Round 7 paused.


## 2026-12-26T20:28:06+01:00 - Round 7 methods registration v1

[[Round 7 inference registration]] freezes 9,999 shared circular draws per length (14 days primary, 7 and 28 sensitivity), cash, passive long and fixed-sizing comparisons, one-sided familywise maxT at 5%. Private market_data/pre_seed_07/inference_v1/registration.json verified against inference07.sha256 in a fresh process. Three synthetic tests passed. Reused development data only. No new performance estimates or Round 7 launch. Next bind the exact run manifest and budget before replay.


## 2026-12-26T21:04:39+01:00 - Round 7 execution design v1

[[Round 7 execution plan]] binds 4,096 complementary sampled state tables and 2,622 feature rules to 23 corrected cells, 154,514 planned trials, 463,542 contrasts and 621 shards. Caps are 24 active hours, two workers, 3 GiB memory and 8 GiB additional storage with 10 GiB free reserve. See market_data/pre_seed_07/run_v1/manifest.json and round07_run.sha256. Fresh verification reproduced all tables and receipt. Seven tests passed. No strategy replay or new performance estimates. Round 7 paused. Next implement and verify the bounded driver and complete-family checks.


## 2026-12-26T21:41:20+01:00 - Round 7 driver verification

[[Round 7 driver verification]] records the pinned round07_driver.py build, native accounting, Windows limits, atomic recovery and complete-family maxT. All 15 synthetic and design tests passed. Driver verification reproduced both frozen receipts. No production namespace, replay or new performance estimates. All 23 corrected passive windows contain review flags, so v1 cannot yield a favorable diagnostic. Keep Round 7 paused. Next decide whether the descriptive output alone warrants the run. Preserve frozen rules and evidence.


## 2026-12-26T21:44:52+01:00 - Passive benchmark quality review

[[Round 7 driver verification]] separates 992 flagged hold bars from 145 flagged daily mark bars and zero flagged planned fill bars. Eight cells lack 34 expected closing observations across 11 UTC dates. Daily mark counts independently matched all 23 clocks. See review_veto07.py and market_data/pre_seed_07/reconcile/veto_review/report.json. The v1 veto prevents favorable labels while finite stale marks can still enter family maxima. Keep v1 intact and Round 7 paused. Next reconcile missing marks and define any amendment prospectively. No trading or performance evaluation.


## 2026-12-26T22:05:07+01:00 - Closing observation reconciliation

[[Round 7 driver verification]] reconciles 34 occurrences to 13 distinct minutes across 11 dates. AAPL has six missing and one conflicting primary minutes. Four EURUSD hours matched 4,809 direct ticks, two Christmas hours had inactive candles on both sides. No unique primary endpoints recovered. Four tests passed. See market_data/pre_seed_07/reconcile/veto_review/endpoints/report.json. All v1 receipts verified, no trading, registration change or price substitution. Round 7 paused. Next specify handling of unavailable marks for prospective review.


## 2026-12-26T22:18:57+01:00 - Round 7 v1 launched

User authorized execution under the existing frozen design after the endpoint review. Verified the first three replay markers under market_data/pre_seed_07/execution with the round07_run.sha256 digest. [[Round 7 driver verification]] remains binding. All passive holds trigger review and 34 unavailable mark occurrences limit interpretation across the family. Descriptive screening only. No new registration, tuning, ranking or selection. Next verify all replay and null shards before reporting.


## 2026-12-26T22:45:53+01:00 - Round 7 v1 completed

[[Round 7 results]] records 154,514 trials, 621 replay and 1,863 null shards in 1,590.969 seconds. round07_report.py verified all checkpoints, daily returns, zero exit failures, pooled maxima and adjusted p-values. Active neural medians were net -0.0632%, Sharpe -0.440, drawdown 0.6326%, 75 trades, PF 0.808 and 527 cash decisions with one adverse tick per fill and registered fees. Zero trials met all nine statistical checks. All passive holds flagged and 34 unresolved mark occurrences affect interpretation. Descriptive only. Archive preserved. Next address mark provenance prospectively before further inference.


## 2026-12-26T23:14:21+01:00 - Faster Round 7 replay verified

[[Batch replay efficiency]] records 772.140 seconds versus 1,590.969 seconds for the complete workload. Native accounting and exact schedule reuse cut replay time. Splitting bootstrap draws was slightly slower. round07_speed_report.py matched all 2,508 private payloads byte for byte. Nineteen tests passed. [[Round 7 results]] and limitations remain unchanged, including active neural medians of -0.0632% net, -0.440 Sharpe, 0.6326% drawdown, 75 trades, 0.808 PF and 527 cash decisions with one adverse tick per fill and registered fees. Original driver and archives preserved. Next focus performance work on the bootstrap.


## 2026-12-26T23:43:50+01:00 - Bootstrap acceleration verified

[[Batch replay efficiency]] records 205.91 seconds across three checkpoint intervals versus 354.45 original and 365.28 split-draw seconds. round07_block_bench.py matched all 1,863 null shards and family bytes against v1, with separate direct comparison to fast_v1. All 24 tests passed. No new strategy replay or change to [[Round 7 results]], costs, vetoes or unresolved mark limitations. Use the verified reducer for future engineering integration and retest after changes to BLAS or hardware.


## 2026-12-26T23:54:28+01:00 - Combined Round 7 timing and parity

[[Batch replay efficiency]] records 553.00 seconds versus 1,590.969 seconds originally, including both optimized stages. round07_combined.py compared 2,508 result payloads directly with the frozen archive in 15.547 additional seconds. All matched. [[Round 7 results]] remain descriptive with the same missing-mark and veto limits. Active neural medians remain -0.0632% net, -0.440 Sharpe, 0.6326% drawdown, 75 trades, 0.808 PF and 527 cash decisions after one adverse tick per fill and registered fees. Preserve receipts and use this timing as a baseline for future engineering comparisons.


## 2026-12-27T00:20:39+01:00 - Round 7 one-second feasibility

[[Batch replay efficiency]] records two fresh runs, 578.797 and 541.234 seconds. Both matched all 2,508 archived payloads and 31 tests passed. One-second fresh target unmet. Reading the checked family with round07_cached.py took a median 0.253 seconds over ten launches. [[Round 7 results]] remain descriptive with the same missing-mark and veto limits. Active neural medians remain -0.0632% net, -0.440 Sharpe, 0.6326% drawdown, 75 trades, 0.808 PF and 527 cash decisions after one adverse tick per fill and registered fees. Preserve receipts. Any future hardware or algorithm benchmark must retain full workload parity.

## 2026-12-27T00:31:05.1630640+01:00 - Round 8 completed

[[Round 8 results]] records 100,000 two-feature strategies across 23 cells in 331.906 seconds. See ENGINE.md, round08.sha256 and market_data/pre_seed_08. All 30 tests passed. round08_report.py verified all signals, returns, exits, pooled maxima and adjusted values. Active neural medians across 37,156 trials were net -0.0812%, Sharpe -0.749, drawdown 0.4052%, 86 trades, PF 0.765 and 1,574 cash decisions with one adverse tick per fill and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Zero passed all nine checks. All passive holds flagged and 34 unresolved mark occurrences remain. Descriptive only. Resolve mark provenance before validation.

## 2026-12-27T01:12:42.9299202+01:00 - Round 9 completed

[[Round 9 results]] records 1,000,000 signed three-feature rules across 23 cells in 1,996.906 seconds. See ENGINE.md, round09.sha256 and market_data/pre_seed_09. Three new tests passed. round09_report.py verified all signals, compounded returns, exits, pooled maxima and adjusted values. The 275,466 active neural trials produced 245,933 distinct active histories. Medians were net -0.0517%, Sharpe -0.789, drawdown 0.2121%, 46 trades, PF 0.736 and 2,273 cash decisions with one adverse tick per fill and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Zero passed all nine checks. All passive holds flagged and 34 unresolved mark occurrences remain. Descriptive only. Resolve mark provenance before validation.

## 2026-12-27T16:43:59.7126602+01:00 - Round 10 completed

[[Round 10 results]] records 10,000,000 new signed three-feature rules across 23 cells in 15,255.844 seconds. See ENGINE.md, round10.sha256 and market_data/pre_seed_10/audit_01.log. Five tests passed. round10_report.py verified all signals, compounded returns, exits, pooled maxima and adjusted values. The 2,756,534 active neural trials produced 2,309,513 distinct active histories. Medians were net -0.0512%, Sharpe -0.786, drawdown 0.2108%, 46 trades, PF 0.736 and 2,275 cash decisions with one adverse tick per fill and per-side fees of 1 bp AAPL, 10 bp crypto and 0.35 bp FX. Zero passed all nine checks. All passive holds flagged and 34 unresolved mark occurrences remain. Descriptive only. Resolve mark provenance before validation.
