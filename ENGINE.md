# Strategy engine quick start

See the [Rust build and verification guide](engine_rs/README.md) for native replay and combination screening. Python remains the checkpoint reference.

Engine development is confined to 1 November 2020 through 30 November 2021 UTC. The exclusive upper bound is 2021-12-01. Read the [vault design and results](Research/Research/Strategy%20engine%20development.md) before making changes. Earlier checkpoints are incompatible. Ignore older 2025 engine examples in archive guides.

Use Python 3.11+ with NumPy, pandas, tzdata and the local DuckDB package in market_data/common/deps. Run from the workspace root in PowerShell.

```powershell
$python = "$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
rtk proxy $python -m unittest -v test_engine test_timeframes
rtk proxy $python prototype_check.py
rtk proxy $python audit_walk.py
```

The benchmark runs both directions separately and audits the results. The last command repeats only the audit. Existing compatible checkpoints resume automatically. For a synthetic search use research_engine.py with --direction long, short or both. The optional --fee-rate is a decimal per side. Use a new checkpoint path for any changed settings. Version 3 defaults to 10 bp for crypto and MOCK, 1 bp for AAPL and 0.35 bp for EURUSD.

The [summary](market_data/walk_forward_v3/summary.csv) aggregates [individual runs](market_data/walk_forward_v3/runs.csv). Review [monthly decisions](market_data/walk_forward_v3/folds.csv) and [equity](market_data/walk_forward_v3/equity.csv). The daily equity and bar_return fields reset within each fold. continuous_equity and runs.csv carry forward P&L across months. Stress results keep orders fixed and double fees. development_diagnostics.py applies only to archived version 2.

## Passive benchmark gate

Only groups with benchmark_pass=True in summary.csv advance to further research. The audit checks each seed after selection, including every cash day from July through November 2021. A strict majority must pass. runs.csv reports each path's net returns, excess returns and required_net. The frozen archive predates this screen.

Each path must trade and beat cash, a same-direction hold of its own instrument and long SPY by strictly more than 0.50 percentage points of account return. Shorts must also beat short SPY. MIN_LEAD in benchmark_gate.py is a research convention. Rerun both audits after changing it. The comparison uses one $2,000 position on $10,000 at the first open through the last close with one adverse tick per fill and the engine's fees. SPY uses AAPL pricing costs and only full US sessions inside the path. Overnight exposure differs from intraday strategies. Price returns exclude dividends, borrow, funding and interest.

Keep the [Yahoo Finance daily SPY response](https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=1625097600&period2=1638316800&interval=1d&events=div) at market_data/spy_jul_nov_2021.json. Missing inputs stop the audit. Run `rtk proxy $python -m unittest test_benchmark_gate` and `rtk proxy $python -c "import audit_walk as a,seed_round as s; a.audit(s.ROOT,s.BUDGET); a.audit()"`.

## Saved strategies and larger seed round

The [frozen AAPL and ETHUSDT long strategies](market_data/saved_strategies/v3_AAPL_ETH_long/README.md) include all five monthly selections for each seed and arm. Filter [folds.csv](market_data/saved_strategies/v3_AAPL_ETH_long/folds.csv) by symbol, seed and arm to recover a path. Each corresponding SQLite file holds that month's training history and model state. Validate the snapshot against sha256.json before reuse. Keep it separate from new runs.

Run the following from the workspace root with the interpreter above. The first command uses four local worker processes, resumes its own checkpoints and audits the results. The second compares the nested 40 and 100 proposal budgets on identical seeds.

```powershell
rtk proxy $python seed_round.py
rtk proxy $python seed_coverage.py
```

Round 01 uses seeds 47–51 and 100 unique proposals per arm within each monthly search. See [summary](market_data/seed_round_01/summary.csv), [monthly selections](market_data/seed_round_01/folds.csv), [individual results](market_data/seed_round_01/runs.csv), [coverage](market_data/seed_round_01/coverage.csv) and [changes by decision](market_data/seed_round_01/budget_decisions.csv). Counts refer to proposed settings, excluding adjacent robustness probes. Settings recur across searches. No new history is introduced.

## Reading a run

Use run_engine(40)["selected"] for actual decisions. A null value means cash. Diagnostic rankings include eligible rules even if rejected by the score or profit gates. SQLite state.payload contains settings, data fingerprint, pending batch, training losses and network weights. Each trials.result holds a rule, adjacent probes, scores and rejection reasons. Inspect thin rules with this query.

```sql
SELECT arm, id, result FROM trials WHERE json_extract(result, '$.eligible') = 0;
```

- Synthetic daily prices use independent random shocks. The first 50 bars warm up indicators and the final 20% stay out of the search. No holdout score is calculated.
- MA parameters are fast and slow close averages. Breakout parameters are prior range length and buffer in basis points. A close above or below the buffered range signals long or short.
- Each permitted signal opens at the next open with 20% of starting capital and closes that bar. Each buy pays one tick more and each sale receives one tick less. EURUSD uses 0.00001 and AAPL, BTCUSDT, ETHUSDT and synthetic MOCK use 0.01. No percentage slippage override is accepted. Custom rows require symbol and timestamp. Include end_exclusive for interval checks and frame for non-daily bars.
- Sharpe uses net equity returns, including flat bars, with zero cash yield. Daily Sharpe scales by the square root of 365 for crypto or 252 otherwise. Other frames report per-bar Sharpe. Profit factor divides positive net trade P&L by absolute negative net P&L. Zero denominators give null. Drawdown uses closing equity.
- Profit is net return, risk is maximum closing equity drawdown, consistency counts profitable complete 20-bar periods, and accuracy counts correct open-to-close calls before costs. Ties count as misses. Sample eligibility requires 20 trades, five complete periods and defined Sharpe. The vault records the score and final decision gates.
- Ten random trials start each arm. After each full batch the network learns standardized scores from eligible guided trials only. Each objective nominates two unused settings, with two more chosen randomly. With fewer than two eligible trials selection stays random. The independent random arm can overlap the guided arm.
- SQLite logs each trial using WAL with normal synchronization. Application interruptions can resume mid-batch. Power loss may roll back recent commits. Keep any adjacent WAL files with the database while open.

Training loss measures fit on seen trials. Comparing the best of many rules on one noise path cannot establish a predictive advantage.
