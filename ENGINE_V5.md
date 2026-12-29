# V5 research engine runbook

Status before Seed Round 2. Read the [vault methods and evidence](Research/Research/Pre-seed%20engine%20validation.md) and [parameter reference](Research/Research/Strategy%20parameter%20reference.md). The four local symbols, inclusive November 2020 through November 2021 boundary, 10,000 account, 20% initial notional and one adverse tick per fill remain in force. Keep outputs private under market_data. No command below places orders or requests provider data.

## Build and regression tests

Run from the workspace root with the documented local runtime. Rust builds the CLI and an in-process library. Python owns contiguous buffers passed to Rust. Never load an untrusted replacement DLL. Close long-lived Python processes using the library before rebuilding on Windows.

```powershell
$python = "$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
rtk proxy cargo build --release --offline --manifest-path engine_rs/Cargo.toml
rtk proxy cargo test --offline --manifest-path engine_rs/Cargo.toml
rtk proxy cargo clippy --offline --manifest-path engine_rs/Cargo.toml --all-targets -- -D warnings
rtk proxy $python -m unittest test_readiness test_parameters test_engine test_timeframes test_benchmark_gate
```

The V3 executable modes remain available. Native V5 uses the package under engine_rs/target/release and the existing daily input checksums. See [Rust preparation](engine_rs/README.md) to recreate the input directory. DuckDB and the history Parquet files are needed for intraday bars and the inventory audit. If using only the diagnostic reference executor, unquoted single-rule calls can fall back to the CLI. Install the release library for training, compact screening or quoted fills.

## Checks that do not start a seed round

```powershell
rtk proxy $python development_audit.py
rtk proxy $python readiness_benchmark.py --audit
rtk proxy $python readiness_benchmark.py
rtk proxy $python readiness_report.py
```

These refresh only diagnostics under market_data/pre_seed_02. The inventory reads local manifests, approved historical partitions and FX ticks. The sensitivity check executes one fixed rule, plus a fixed hourly execution comparison. The throughput test uses 250 synthetic bars per symbol. The final script checks the archived Round 1 forward ledger and runs a synthetic adaptive workflow in a temporary directory. No real-data adaptive search is launched.

## Interfaces

- **Native execution.** native_v4.py uses ctypes with shape and finite-value checks. engine_rs/src/lib.rs provides the library interface. Rust handles position accounting, rolling reductions, six univariate smoothing kernels, neural fit and inference and parallel batch execution. Python manages data, feature composition, PCA through NumPy, probabilistic scenarios, adaptive proposals, SQLite, validation and reporting. This remains a hybrid engine.
- **Batch evaluation.** Panel.batches shares one decision sequence and yields individual execution paths. Panel.screen accepts a matrix with columns holding, trailing, stop, target. Use at most 100,000 rows per call. Four worker threads at most, one reusable path buffer each. The 64 MiB per-panel cache evicts old arrays. Input bars, external series, SQLite and inference arrays are additional memory. Treat panel inputs as immutable.
- **Streaming screen.** screen_v5.py PLAN NEW_DIRECTORY writes plan.json and screen.csv. Axes may only vary holding, trailing, stop and target. A forecast-dependent barrier change requires recomputing signals, so it is rejected. Default chunk size is 16,384. The compact screen records metrics, without fitting a network, modifying supervisor state or testing future profitability. Single-path Sharpe is per bar outside daily frames.
- **Adaptive workflow.** parameter_engine.py accepts the existing plans. Add a walk_forward object with budget, five distinct seeds, adaptive set to true and optional reps (default 499). The budget is per arm per fold, bounded by the initial distinct specifications. Use a fresh folder per experiment. This command runs a search when invoked without --check. It is intentionally not invoked for Round 2. The --check switch counts specifications; it does not certify external data.
- **Checkpointing.** SQLite WAL records each completed arm batch. A crash can discard an incomplete batch. Reopening an identical fold reconstructs training deterministically from the stored evaluations. Budgets may increase with the same configuration. Seeds, candidate pool, input values, costs and adaptive setting affect the fingerprint. Keep SQLite WAL files with active databases. Use a fresh folder for any code or data revision. Every training result contains entry/exit neighbors, rejection reasons and a matching daily return series. The adaptive operators use training information only.
- **Inference.** selection_tests.validate accepts time-by-candidate simple net returns with identical timestamps and an optional aligned benchmark return vector. It defaults to cash. No NaN padding. Use candidate identifiers in the returned column order. The per-fold selection reports include identifiers and all evaluated neighbors. The combined report includes decisions, ledgers, generated rules, monthly cash choices, four leaderboards, passive gates and conditional inference. Each forward path keeps its original chronology. Missing external validity or a positive bootstrap result alone cannot approve a candidate.

## Data contracts

verified_inputs.py consumes newline-delimited JSON and writes a new file. Use the releases, depth or fills mode followed by the input and destination paths. The first two modes output CSV columns source, observed, available, value for --features. Timestamps require offsets. External inputs need evidence of calibrated publication, arrival and processing times, and appropriate data rights.

- All releases and depth messages include observed, published, received and optional processing_seconds. The normalized feed requires monotonically increasing effective availability. Do not silently sort revisions into the past.
- Macro rows use kind macro, source, value and nonnegative revision. Optional consensus requires consensus_available before first publication. Exported names end in .value and .surprise. Keep the release and its reference period distinguishable. Use a new source for a new definition.
- Option rows use kind option, source ending in .contract_id with the actual contract identifier, contract_id, underlying_symbol, underlying, right (call or put), strike, expiry, bid, ask and optional iv. Outputs are .mid, .spread, .moneyness and .iv when supplied. No synthetic chains or inferred missing IV.
- Depth rows use symbol, venue, kind snapshot or delta, id, previous_id for deltas, bids, asks, buy_volume and sell_volume. Each update is [price,absolute_size]. Zero removes a price. Input adapters must normalize vendor sequence conventions and trade classification. Snapshots reset comparisons. One venue per output. Missing predecessors, crossed books, inadequate depth and gaps fail closed. Default depth features use 1, 5, 10, 20 and 50 levels. This is a market-by-price replay, not an order queue simulator.
- Fills mode also needs --cut with a timezone-aware split. Each observation has symbol, timestamp, side buy or sell, reference, fill, quantity and fee. Supply at least 20 real observations on each side of the cut per instrument. The report estimates average relative fees on the earlier slice and reports later errors and observed adverse ticks. It never silently changes engine fees or one-tick slippage.
- For daily EURUSD add quoted set to true at plan level after running development_audit.py. The engine buys at the observed ask plus one tick and sells at the bid less one tick. Short barriers and marking use ask bars. Other frames and symbols reject quoted mode. The unquoted reference path is retained for comparison.

## Limits

The large execution grid is a stream of fixed signal and risk variants. The adaptive search holds its initial pool, signatures, model features and sampled return family in memory. Keep initial pools bounded. Validation refuses large inference matrices above the documented code limits. Do not use the compact throughput number to forecast neural, simulated-path or database workloads. The vault report lists unresolved real-data validation and the difference between screening and statistical evidence.
