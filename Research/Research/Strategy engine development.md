# Strategy engine development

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
