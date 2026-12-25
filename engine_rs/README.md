# Rust daily research engine

Build from the Quant workspace root with stable Rust (tested on Windows MSVC 1.100). The crate uses only the standard library. The Python interpreter and local DuckDB installation from [ENGINE.md](../ENGINE.md) are needed for preparation and verification. The executable runs without Python after preparation.

## Reproduce

Use a fresh destination for each command. Existing directories are protected. The input folder contains local research data and random streams. Keep it private. To refresh it from the approved in-sample files, run rust_inputs.py. The script checks the Parquet manifests and emits SHA-256 digests. The Rust executable checks timestamps, interval ordering and supported symbols. The verifier checks the prepared input digests.

```powershell
$python = "$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
rtk proxy $python rust_inputs.py
rtk proxy cargo test --offline --manifest-path engine_rs/Cargo.toml
rtk proxy cargo build --release --offline --manifest-path engine_rs/Cargo.toml
rtk proxy engine_rs/target/release/engine_rs.exe replay market_data/rust_v3/input market_data/rust_v3/replay_new
rtk proxy $python rust_verify.py market_data/rust_v3/replay_new
rtk proxy engine_rs/target/release/engine_rs.exe screen market_data/rust_v3/input market_data/rust_v3/screen_new
rtk proxy $python rust_verify.py sweep market_data/rust_v3/screen_new
```

## Modes

- **replay** runs the V3 algorithm in Rust. Seed inputs contain initial network weights and permutation indices only. They contain no chosen strategies or outcomes. Four market workers each run five eight-month training windows and five subsequent monthly tests. The 4–96–96–4 network trains for 50 epochs after each guided batch of ten. Both arms search 100 candidates for each side and seed 47–51. The scoring table caches the base grid per market, fold and side. Only proposed candidates enter the search and only eligible guided candidates update the network. The output contains ordered trials, fold decisions, daily fills and continuous runs. No mid-run SQLite resume or trained-weight export is implemented in Rust. Retain the Python runner for checkpoint workflows.
- **sweep** measures training throughput on a separate combination grid. Enter only if both a moving-average rule and a buffered breakout signal the requested direction. Each of 396 moving-average pairs combines with 418 breakouts. Multiply by two sides, four markets and five training windows for 6,621,120 evaluations. Each thread reuses signal arrays and fills and accumulates one path at a time. Output includes block totals and 800 deterministic samples. Zero-based rule IDs 0–395 denote moving averages, 396–813 denote breakouts. The month is the upcoming validation month. No validation returns enter this screen.
- **screen** performs the sweep and additionally streams every sample-eligible result to a per-market CSV. Sample eligibility requires at least 20 trades, 100 scored bars and defined Sharpe. This does not impose V3 profitability, neighborhood or concentration gates. There is no neural selection, forward test or edge claim for these paired rules. The two stress columns remove the best trade or double fees on fixed fills. See [the vault](../Research/Research/Strategy%20engine%20development.md) for definitions and caveats.

All modes enforce November 2020 through November 2021 UTC and one adverse tick per fill. Daily bars use epoch minutes with end exclusive. The prepared availability flag combines the opening-minute and prior-gap tests. Cash fills use zero entry, exit and units. NaN denotes an undefined ratio. Returns and drawdown are fractions. Fees and slippage are quote-currency amounts. Initial equity is 10,000 and fixed entry notional is 2,000.

## Validation

The verifier compares each Rust proposal's metrics with an independent Python calculation of that same rule. It separately counts proposal-order differences from the archived seed round, checks every selected rule, and reconciles every forward ledger and continuous result. Absolute tolerance is 1e-9 and relative tolerance is 1e-10. Add --strict after the output directory to fail on any proposal difference as well. The original replay differed at 32 of 40,000 proposal positions across two guided searches. All final decisions and tested metrics agreed. Neural arithmetic uses native floating-point reductions. Exact sequence identity is not guaranteed. The sweep check samples all four markets, both sides and all five folds. It does not recompute the full grid in Python.
