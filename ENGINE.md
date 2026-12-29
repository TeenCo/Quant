# Strategy engine quick start

## Round 10 descriptive screen

See [Round 10 results](Research/Research/Round%2010%20results.md). The one-time `round10.py freeze` created round10.sha256 and market_data/pre_seed_10/design_v1. Trial i uses triples.npy row i // 2, positive for even i and negative for odd i. Cell assignments are in shards.csv. Contrast IDs 3i through 3i+2 represent cash, passive long and fixed sizing. Round 9 triples are excluded. The new execution cap is 16 GiB with a 10 GiB free disk reserve. The driver resumes matching checkpoints under the receipt digest. Groups contain up to 16 batches in shard order, with all groups contributing to a single family maximum per draw and length.

    rtk proxy $python -m unittest test_round10 test_round09
    rtk proxy $python round10.py execute
    rtk proxy $python round10_report.py

Use the report alone for read-only verification after completion.

## Round 9 descriptive screen

See [Round 9 results](Research/Research/Round%209%20results.md). The one-time `round09.py freeze` created round09.sha256 and market_data/pre_seed_09/design_v1. Trial i uses triples.npy row i // 2, positive for even i and negative for odd i. The cell assignment is in shards.csv. Contrast IDs 3i through 3i+2 represent cash, passive long and fixed sizing. The execution directory uses the new receipt digest. The driver verifies the frozen Round 7 environment and new tables and resumes only matching checkpoints. It retains the 24-hour active limit, 3 GiB process limit, 8 GiB output limit and 10 GiB disk reserve. Archive compression is lossless.

    rtk proxy $python -m unittest test_round09
    rtk proxy $python round09.py execute
    rtk proxy $python round09_report.py

Use the report alone for read-only verification after completion.

## Round 8 descriptive screen

See [Round 8 results](Research/Research/Round%208%20results.md). The one-time `round08.py freeze` created round08.sha256 and private market_data/pre_seed_08/design_v1. Trial IDs are zero-based rules.csv row ordinals with contrasts 3i through 3i+2 for cash, passive long and fixed. The driver checks the Round 7 design, build, input files and new tables before replay. It uses the same resource limits and a separate execution directory keyed by the new digest. Keep that archive and both rounds' receipts intact.

    rtk proxy $python -m unittest test_round08
    rtk proxy $python round08.py execute
    rtk proxy $python round08_report.py

Execution resumes verified checkpoints. For read-only verification after completion use the report alone. The new family has no independent confirmation status.

## Round 7 single-cell timing and cached access

The [timings](Research/Research/Batch%20replay%20efficiency.md) distinguish a fresh benchmark from access to the immutable historical family. Use the registered Python runtime at the project root.

    rtk proxy $python -S round07_cached.py
    rtk proxy $python round07_stream.py verify
    rtk proxy $python -m unittest test_round07_turbo test_round07_blocks test_round07_fast test_inference07 test_round07_driver test_round07_plan

The first command verifies the saved family digest and extracts all 14 arrays. In Python, round07_cached.load() returns the NumPy arrays. This path does not check the current market inputs or run the engine. The second command compares the 2,508 fresh stream payloads with the original. The tests deliberately trigger a caught native assertion for an invalid clock. Run the tests in a fresh process to initialize single-threaded BLAS before NumPy.

Use round07_single.py to compile the specialized DLL in a fresh copy with the original Rust source. It refuses to overwrite a DLL. The previous combined DLLs are also required. The experimental round07_stream.py and round07_turbo.py commands take benchmark for a fresh run or verify for an existing build. Each benchmark requires a new output directory. Neither replaces the frozen driver. The fastest measured run is market_data/pre_seed_07/stream_v1/238b1dba1847a272e83f06ec7d4ad1efa9919ecae98cf0b6dada614c84b2f4ef.json. Cached process timings are in the same directory in cached_timing.json.

## Combined Round 7 benchmark

Run `python round07_combined.py verify` for direct comparison with all 2,508 original result payloads and receipt checks. The [combined benchmark](Research/Research/Batch%20replay%20efficiency.md) used the two measured DLLs below. See market_data/pre_seed_07/combined_v1/996c6ec8ee60b03ee07f84035bde69f611a6747523ac9e0f7c4738611c5e56cd.json for the timing record. The benchmark command `python round07_combined.py benchmark` requires a fresh build directory and refuses to overwrite an existing run. It generates both replay and bootstrap outputs with the original v1 guard limits, with no change to the original driver.

## Round 7 bootstrap acceleration

The [bootstrap measurements](Research/Research/Batch%20replay%20efficiency.md) cover the previously archived panels. Use `python round07_block_bench.py verify` for direct comparison of all 1,863 bootstrap payloads and the family file. The isolated `benchmark` option recalculates missing shards, checks each against the original before commit and never writes to the original archive. It temporarily installs `round07_blocks.Reducer()` as the per-shard reducer and restores the original on exit. Use a fresh private namespace for new builds. Keep this separate from the earlier split-draw adapter and the frozen production driver.

The completed build directory is market_data/pre_seed_07/blocks_v1/ffb38f6dc766beed3fb092534ef4bd0277665dbb2daadb5ffb7ffb43aa845881. See timing.json there. Reuse the measured DLL for verification. A fresh build on another host may have different bytes. Compile only in a fresh copy with the blocks_v1 directory created first.

    rtk proxy rustc --edition=2024 --crate-type cdylib -C target-cpu=native -O round07_blocks.rs -o market_data/pre_seed_07/blocks_v1/blocks.dll
    rtk proxy $python -m unittest test_round07_blocks test_inference07 test_round07_driver test_round07_fast test_round07_plan
    rtk proxy $python round07_block_bench.py benchmark

## Optional Round 7 acceleration

See [timing and parity results](Research/Research/Batch%20replay%20efficiency.md). The frozen v1 entry point remains unchanged. The reusable fast function is `round07_fast.replay(cell, rules)` with the same single-cell interface as `round07_account.replay`. Supply the verified neural and fixed engines and original cell tuple from load_cell. The accelerated adapter is scoped to the engineering process. Use a separate build identity and archive for future integrations.

The following checks use the private DLL and existing completed verification run. The report compares files directly without executing strategies.

    rtk proxy $python -m unittest test_round07_fast test_round07_driver test_round07_plan test_inference07
    rtk proxy $python round07_speed_report.py

To reproduce from source on a compatible Windows host with the original archive, first create market_data/pre_seed_07/fast_v1 if absent. Preserve existing build artifacts. Compile in a fresh copy if rebuilding. The isolated benchmark checks each new payload against the original receipt before committing it and resumes matching checkpoints. A resumed invocation does not measure a fresh run.

    rtk proxy rustc --edition=2024 --crate-type cdylib -C target-cpu=native -O round07_fast.rs -o market_data/pre_seed_07/fast_v1/audit.dll
    rtk proxy $python round07_speed.py benchmark

The measured fast build is e5fef4cbb5917c3237441777be35197e954db66e26257c0402ea41cb58eccb78. The timing report is the corresponding JSON in fast_v1. The original methods and trial receipts remain authoritative.

## Round 7 v1 completed

The [results](Research/Research/Round%207%20results.md) supersede earlier pause and launch instructions below. The private completed archive is in market_data/pre_seed_07/execution/a8ba6ad9e8c01d6c3ea8e889487828e9c7ab31491fb16aa12bbb7677b46e480f. Use `python round07_report.py` for the read-only verification and aggregate report. The family SHA-256 is e824158c083ab6a4ad12311181ff38f4a023d6b4de985ed9b5912126025f2e18. Do not restart the driver to inspect results. Unresolved marks and the all-cell veto limit interpretation to descriptive screening.

## Closing observation evidence

The [closing review](Research/Research/Round%207%20driver%20verification.md) accounts for all 34 occurrences. Use the project DuckDB environment with `python reconcile_closes07.py` and `python -m unittest test_reconcile_closes07`. The audit reads the local primary and reference archives, including three additional direct Dukascopy hours logged in veto_review/direct_retry.csv. It writes only private evidence under market_data/pre_seed_07/reconcile/veto_review/endpoints. Use occurrences.csv for the cell mapping and aapl.csv and eurusd.csv for source checks. The report's recovered count is zero. No revised veto has been registered. Round 7 remains paused.

## Passive benchmark quality review

Run `python review_veto07.py` for the metadata audit only. See [the veto review](Research/Research/Round%207%20driver%20verification.md) and private market_data/pre_seed_07/reconcile/veto_review/report.json, cells.csv and events.csv. All v1 holds encounter warnings. Eight cells have missing expected close observations at daily marks. Their finite recorded prices can enter family maxima before the final veto. Resolve mark provenance and handling before relying on inference. The current driver and receipts remain unchanged and paused.

## Round 7 driver verification

From the project root use the pinned interpreter. Both commands leave the live execution namespace untouched.

    rtk proxy $python round07_driver.py verify
    rtk proxy $python -W error::ResourceWarning -m unittest test_round07_driver test_round07_plan test_inference07

The [verification record](Research/Research/Round%207%20driver%20verification.md) explains why all 23 passive windows trigger the v1 review veto. No live run has started. The implementation supersedes the pending driver step below. Do not edit the frozen execution plan or methods in place.

The separate production entry point requires the execute argument followed by the full run digest in round07_run.sha256. It checks the build receipt round07_driver.sha256, uses a Windows job and writes only under market_data/pre_seed_07/execution/<run digest> for trial outputs. An identical invocation resumes after interruption. Preserve the journal and evidence on any error. Never reset a budget, edit a marker or infer from a partial family. A watchdog stop exits with code 75. Investigate the clock, storage and reserve before any retry.

Read completed artifacts through round07_guard.Store with their matching identity and .ok file. Payloads are NumPy archives without pickle. replay_N contains IDs, support counts, schedule and path hashes, 395 daily returns, decision counts, native metrics and review causes in neural then fixed order. passive_CELL holds daily returns and accounting metadata. null_L_N binds the observed statistics and replicate maxima to both sources. Only family with its completion marker provides adjusted values. Its rows follow lengths [14,7,28] and columns follow contrast ID. Gains use trial ID then cash, passive long and fixed. Report median denominators separately and retain every veto.

## Frozen Round 7 execution design v1

Read [the execution plan](Research/Research/Round%207%20execution%20plan.md). Use `python freeze_round07.py verify` and `python -m unittest test_round07_plan test_inference07` from the workspace root with the registered Python runtime. These commands do not execute strategies. Keep round07_run.sha256 and the private market_data/pre_seed_07/run_v1 directory unchanged. Verification checks the earlier methods receipt, inputs, execution plan, generator, native binary and all four reconstructed tables against the run receipt.

The 6,718 rules produce 154,514 planned trials in 621 shards and 463,542 contrast slots. The design supersedes the pending manifest step below. The new catalogue and ledger are frozen. The driver for checkpointed benchmark replay, budget enforcement and complete-family inference still requires implementation and separate verification. No launch.

## Round 7 methods registration v1

Read [the protocol](Research/Research/Round%207%20inference%20registration.md). Use `python register_inference07.py verify` and `python -m unittest test_inference07` from the workspace root. The private market_data/pre_seed_07/inference_v1 directory contains registration.json and shared block starts. The receipt is inference07.sha256. Verification checks the receipt, source and data hashes and regenerated starts. Preserve v1 unchanged. This is a local record without an external timestamp authority.

The registration pins the method and draws only. No Round 7 launch or performance test. Bind the complete trial manifest to the receipt before execution. The statistics helpers require prechecked return contrasts and a complete family reduction. They do not enforce shard completeness or implement the benchmark replay pipeline. Never use partial maxima for inference.

## Cross-cell diagnostics

After the corrected dependence audit, run `python cross_cell07.py` and `python -m unittest test_cross_cell07 test_dependence07 test_interruptions07 test_reconciled07`. See [cross-cell results](Research/Research/Round%207%20reduction.md). Private output under market_data/pre_seed_07/reconcile/dependence/cross_cell includes report.json and per-cell-pair CSVs for full, early, late, clear and unflagged_dates samples. The script verifies upstream hashes and reads existing returns. It never launches a screen. Pooled participation ratio 8.03 measures concentration only. Preserve all trials and align future inference across UTC dates.

## Corrected Round 7 dependence audit

Use the [corrected state review](Research/Research/Round%207%20reduction.md) and ReconciledReplay07 with the attributed ETHUSDT_15m_v2 grid. After attribution, run `python dependence07.py` and `python -m unittest test_dependence07 test_interruptions07 test_reconciled07 test_reduce07`. This refreshes only descriptive diagnostics under market_data/pre_seed_07/reconcile/dependence. Round 7 remains paused.

Check report.json hashes before reuse. states.csv gives per-cell frequencies and *_states.npy follows each corrected clock with −1 for ineligible rows. counts.csv summarizes cells. Filter groups.csv by key in file order to align with each key's 395-column daily return matrix. Join reconcile/aliases.csv on key and path to key and rule for active histories. Blank dependency means sparse. Use the corrected 6,866 correlation anchors and 7,946 nested representatives only for descriptive analysis. Preserve every original path and attribution. Older grouping counts below are historical.

## Seed Round 02

Read the [vault entry](Research/Research/Seed%20Round%2002.md) and [private results](market_data/seed_round_02/report.md). From the root, seed_round_02.py registers the design before scoring, resumes saved screen blocks and uses fold-specific pools in parameter_search.walk_forward. audit_seed_02.py reconstructs decisions from the registered grid, checks the ledgers and computes conditional statistics. round_02_report.py renders the report. Use the Python runtime below. Keep the registration and saved inputs with the experiment. Changed code or data requires a new output directory. The old pre-seed notes describe the earlier build.

Start with the [V5 runbook](ENGINE_V5.md) and [pre-seed verification record](Research/Research/Pre-seed%20engine%20validation.md). V5 adds native batch execution, adaptive discovery, selection tests and intraday folds. The sections below also describe the earlier V3 and V4 interfaces.

## V4 parameter plans

Read the [parameter reference](Research/Research/Strategy%20parameter%20reference.md) and [Rust setup](engine_rs/README.md). Build the release executable and prepare the approved inputs before testing. These commands use the workspace root and the interpreter below. The check command only validates and counts specifications.

```powershell
rtk proxy cargo build --offline --release --manifest-path engine_rs/Cargo.toml
rtk proxy $python parameter_engine.py parameters/components.json market_data/plan_check --check
rtk proxy $python -m unittest test_parameters test_engine test_timeframes test_benchmark_gate
```

For individual diagnostics omit --check and give a fresh output directory. External feature plans require --features pointing to timestamped CSV. See [the compound example](parameters/eurusd.json) and [the depth example](parameters/level2.json). A plan with a walk_forward object and explicit budget and seeds selects the daily rolling search instead. This is separate from the archived V3 seed rounds.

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

## Pre-Round 03 diagnostics

Use exposure_search.TrainingPool(panel, specs, cut).search(seed, budget=30, guided=True, adjusted=True) for the new fixed-shortlist comparison. Run guided=False for its random control. Set adjusted=False for legacy scoring. Each pool clips to the supplied cutoff. Supply the correct training start and a training-only shortlist. Preserve the registered V5 adaptive runner for historical reproduction. The new comparison runs in memory and has no checkpoint resume or promotion authority.

From the workspace root with the release Rust library built, run these offline commands in order.

```powershell
python behavior_audit.py
python supervisor_audit.py
python supervisor_report.py
python -m unittest test_exposure test_readiness test_parameters test_engine test_timeframes test_benchmark_gate
```

The first two verify market_data/seed_round_02/registration.json. Outputs under market_data/pre_seed_03 include behaviors.json, proposals.csv for historical attribution, trials.csv for controlled training draws, monthly.csv, runs.csv, daily account contributions in NPY files and tables.md. Reruns replace diagnostic outputs. The vault note [[Neural supervisor diagnosis after Seed Round 02]] defines the measures and limitations.

## Round 3 fixed screen

See [Round 03 screening](Research/Research/Round%2003%20screening.md) for all diagnostics and limitations. The user authorized screening only. Keep earlier optimization routines idle. The 903 retained paths are available in [review.csv](market_data/round_03/review.csv). No individual rule was chosen for deployment.

The run used rustc -O round03.rs -o round03.exe followed by round03.py with the existing release native library. Preserve the frozen executable and private directory. Run audit_round03.py to regenerate the review CSV and checksums from complete ledgers. The freeze file binds code, binaries and the input checksum manifest. Each .bin holds 18^5 rows of little-endian doubles in round03.COLS order. Filter first and pass_flag together for distinct qualifying schedules. Each .input row contains open availability, native single-session net dollars and 90 votes. ID digits in base 18 from least significant to most significant select one vote per group. CSV signed indices use absolute horizons 1 through 9 and negative signs invert the comparison. The rule ID requires both symbol and direction. See prepare in round03.py for the lag formulas. No earlier snapshots are inputs to this screen.

## Probabilistic screening

See [Round 3 forecasts](Research/Research/Round%2003%20probability%20forecasts.md) and [enriched review](market_data/round_03_forecasts/review.csv). session_network.py provides a chronological three-class model and a historical comparison. It is separate from strategy reward learning. In a fresh workspace with the Round 3 archive and native library, build with `rustc -O forecast_grid.rs -o market_data/forecast_grid.exe` and run `python forecast_screen.py`. The output directory must be new. For a separate replay, set forecast_screen.OUT to a fresh Path before calling run(). Run `python -m unittest test_session_network test_parameters test_engine`.

Under market_data/round_03_forecasts, each instrument .bin is a little-endian float32 array with 18^5 rows indexed by numeric rule ID. The 13 columns are scored trade count followed by forecast_screen.FIELDS for long then short. All IDs have scored trades. Each .input holds 90 votes then 12 corresponding daily metrics as float64. The daily CSV contains a binary win indicator in win_rate and the individual probability in mean_p. Summary and review files report averages. Calibration bins are left-inclusive. Only scored trades contribute to probability diagnostics. Original trade metrics include the entire screen. All 903 retained schedules and 64 evenly spaced IDs per instrument were checked against NumPy aggregation. Original performance, cash days and costs remain in the linked screening report and review.

## Seed 4 fixed 100 million screen

The [Seed 4 note](Research/Research/Seed%20Round%2004.md) covers the design, limitations and group diagnostics. Private [group summaries](market_data/seed_04/summary.csv) and [retained rules](market_data/seed_04/review.csv) include probability diagnostics. No adaptive supervisor, tuning or strategy ranking ran.

Build with `rustc -O -C target-cpu=native seed04.rs -o market_data/seed04.exe` in a fresh workspace with the verified daily inputs, Round 3 input snapshots and native library. Run `python seed04.py` then `python audit_seed04.py`. Preserve the registered executable and outputs. The runner checks its registration and skips completed files on resume. The audit regenerates CSVs and checksums. An interrupted .partial file must be archived before retrying that market.

Each instrument ledger is 12,500,000 paired records of 132 bytes. Read with seed04.DT and seed04.COLS. IDs follow (2654435761 × index + 4) modulo 18^7. Decode seven base-18 digits least significant first. Each digit selects a horizon of 1 through 9, with digits 9 through 17 negating the vote. The review CSV uses signed horizons. Flags use bit values 1 for first occurrence, 2 for preliminary pass and 4 for retained. Fields are stored as float32 after float64 calculation. A ledger row pairs long and short evaluation for the same calendar. Inputs are 142 float64 fields per session, comprising 126 votes, availability, two native net dollar outcomes, forecast eligibility and six daily diagnostics per direction. The complete trial ledger is private.

## Seed 5 with bounded neural sizing

Historical run only. The 1m and 5m derived files were permanently retired across all dates after Seed 5. The original eight-frame replay instructions below no longer apply to this workspace. The saved summaries and checksums describe the original run. The remaining 199 artifacts match their original hashes. Current loaders and derived-bar builders use 15m, 30m, 1h, 4h, 1d and 1w for screening. Preserve the shared raw minutes for rebuilding longer bars. See the [pre-Round 6 audit](Research/Research/Pre%20Round%206%20review.md) and [sizing controls](market_data/pre_seed_06/sizing.csv). Run pre_seed06.py to reproduce the diagnostic comparison without launching a search.

See the [design and results](Research/Research/Seed%20Round%2005.md), [eight-frame totals](market_data/seed_05/frames.csv), [64 groups](market_data/seed_05/summary.csv), [retained paths](market_data/seed_05/review.csv) and [input coverage](market_data/seed_05/quality.csv). Each retained component ID is a zero-based row of library.npy. For each of six lags starting at i−2, the four inputs test positive body, close above midpoint, positive close return and relative range expansion. Signed one-based input indices invert negative votes. State is twice the positive-return indicator plus the range-expansion indicator. The same causal neural risk schedule applies to all rules of a given side and series.

For a fresh private output directory at market_data/seed_05, compile with `rustc --edition=2021 -O -C target-cpu=native seed05.rs -o market_data/seed05.exe`. Run seed05_inputs.py, seed05_features.py, seed05.py and audit_seed05.py in order. Preserve existing caches and hashes. The extractor requires the local DuckDB dependency. Test with `python -m unittest test_seed05 test_session_network test_engine test_parameters`. Seed 5 tests use the private daily BTC fixtures.

Each .parts file has 850 little-endian int64 rows with trades, three block profits, total profit, largest positive profit and first-occurrence marker. Dollar amounts use microdollars. Each .counts file has 62,500 little-endian uint32 rows indexed by the first pair of choices. Columns count profitable, passing and distinct passing completions and store one canonical passing completion index or UINT32_MAX. The last two choices use 100 possible final rules per third choice. The drop-best check requires combined net above each pair's best trade. Combining exact local masks across disjoint states gives distinct schedule counts within each group. This decomposition requires sizing independent of portfolio history. Do not reuse it for path-dependent drawdown controls. The statistical and execution limitations in the linked report apply.

## Round 7 feature and reduction results

### Current reconciled replay

Read the [interruption audit](Research/Research/Round%207%20interruption%20audit.md) alongside the replay results. Keep AAPL on its original execution basis. The dividend comparison belongs only to the audit. After building the grid below, run `rtk proxy python basis07.py` with the local DuckDB library, then `rtk proxy python interruptions07.py` and `rtk proxy python -m unittest test_reconciled07 test_interruptions07`. See [path attribution](market_data/pre_seed_07/reconcile/path_causes.csv) and [notice evidence](market_data/pre_seed_07/reconcile/interruptions.csv).

For an individual signed schedule call `runner.review_causes(actions, start=signal_timestamps)` after replay. Each count represents a trade with that combination of reasons. The review mask remains conservative. Preserve gap risk and source warnings separately. Never consult the retrospective labels at entry. The current ETHUSDT 15m directory is ETHUSDT_15m_v2. Use the runner to select the correct tape.

Use the [reconciliation report](Research/Research/Round%207%20gap%20reconciliation.md) and [private results](market_data/pre_seed_07/reconcile/replay.json). Changes to the crypto clock invalidate earlier action arrays. Build signals on the new clock using finite feature masks and eligibility. The returned review mask is for retrospective verification only.

```python
from replay_reconciled07 import ReconciledReplay07
runner = ReconciledReplay07('06_BTCUSDT_30m')
# runner.names, runner.values, runner.eligible and runner.start share this grid.
# metrics, review = runner.execute(actions, start=signal_timestamps)
```

The bounded public retrieval script gap_sources07.py is only needed for missing archives. Retain the original manifests and checked sources. To reproduce locally from cached inputs, run the following with the existing Python environment and project DuckDB library. Use a separate directory for any changed design.

```powershell
rtk proxy python gap_spot07.py
rtk proxy python gap_verify07.py
rtk proxy python gap_equity07.py
rtk proxy python gap_fx07.py
rtk proxy python rebuild_spot07.py
rtk proxy python reconciled07.py
rtk proxy python reconciled07.py audit
rtk proxy python -m unittest test_reconciled07
```

The revised 22,905 probes produced 10,098 active histories, 9,229 with review flags and zero exit-size failures. Keep both flagged and clear histories. Do not reuse previous similarity groups. The broader screen remains paused.

### Historical execution review and previous replay entry point

Run `rtk proxy python quality07.py` after the original reduction below, then `rtk proxy python -m unittest test_quality07`. See [report](market_data/pre_seed_07/quality/report.json), [original causes](market_data/pre_seed_07/quality/original.csv), [exit conflicts](market_data/pre_seed_07/quality/incompatible.csv), [bar issues](market_data/pre_seed_07/quality/issues.csv), [path mapping](market_data/pre_seed_07/quality/links.csv) and [revised paths](market_data/pre_seed_07/quality/guarded.csv). The original archives and old replay commands reproduce the baseline.

```python
from replay07 import Replay07
runner = Replay07('06_BTCUSDT_30m')
# Supply signed int8 schedules on the original feature clock.
# metrics, review = runner.execute(actions)
```

Use this entry point to reproduce the earlier 10,100-path baseline. It skips intervals marked inactive by the original candle feed. Later transaction records contradicted some of those labels. Preserve this baseline for comparison.

The [reduction report](Research/Research/Round%207%20reduction.md) supersedes the planning status below. The original 366 columns remain unchanged. Use `features07_flow.for_tape(tape, names)` for the combined 437-column catalogue. Apply the returned validity mask and tape eligibility. Inputs already end at i−2.

With the checked base and raw inputs below, run from the project root in this order. Preserve the pinned inputs and private manifests. Use a separate output location for changed designs.

```powershell
rtk proxy python features07_flow.py
rtk proxy python reduce07.py
rtk proxy python symbolic07.py
rtk proxy python witness07.py
rtk proxy python audit_reduce07.py
rtk proxy python -m unittest test_flow07 test_reduce07
```

Under `market_data/pre_seed_07`, inspect `flow/coverage.csv` and `reduction/counts.csv` for applicability and per-cell counts. In the reduction directory, `projection.json` and `witness.csv` give matching bounds of 2^35 combined histories for one 37-state map. Use `symbolic07.representative(i, groups, free)` with the FX classes and binary states to reconstruct an action table. Keep rejection diagnostics separate from fill equivalence. See `audit.json` and `summary.csv` for the probe audit. Review the 9,234 flagged active paths before interpreting results. The 7,951 similarity representatives have no independence guarantee. The broad screen remains paused.

## Round 7 planning

The [implementation note](Research/Research/Round%207%20feature%20implementation.md) documents the fixed first-pass definitions. The [coverage table](market_data/pre_seed_07/features/coverage.csv) and [input audit](market_data/pre_seed_07/raw_audit.json) are local. From the project root using the existing Python, pandas, NumPy and project DuckDB dependencies, run the following to rebuild or verify the private cache. These commands do not execute strategies.

```powershell
python prepare07.py
python inputs07.py
python features07.py
python -m unittest test_features07
```

The first two commands prepare and audit the raw inputs. The third builds or verifies the 366-column cache, including agreement with the saved pre-Seed 6 grid tapes. Preserve the checked sources, calendar code, pinned dependency files and manifest hashes. Private artifacts are under market_data/pre_seed_07. A source change requires a rebuild. Call from a fresh process after changing inputs.

```python
from features07 import for_tape, read, NAMES
from inputs07 import Prepared

cache = read('BTCUSDT', '1h')
close_at_cutoff = cache['values'][:, NAMES.index('close')]
available = cache['eligible']
volume_inputs = Prepared('BTCUSDT').at_decisions('1h')
# Given an existing full-window checked replay tape
# values, valid = for_tape(tape, ['close', 'true range', 'rolling correlation'])
```

The matrix is already lagged. Combine finite-value masks with eligibility before making a decision. The packed valid array uses little-endian bit order per row. Prepared.observed returns data at bar completion and Prepared.at_decisions applies the embargo. For FX event-level work read only the source interval through i−2 via Prepared.quote_slice. No forecast, sizing, execution or historical archive changes were made.

The [parameter catalogue](Research/Research/Round%207%20parameter%20catalogue.md) and [machine-readable inventory](round07_catalogue.json) list possible inputs and controls by availability. This JSON is descriptive and cannot launch a job. Keep execution constraints fixed. Any implementation needs per-feature clocks, units, masks and cache keys. No reduction or Round 7 run has started.

## Round 6 screening results

See [Seed Round 06](Research/Research/Seed%20Round%2006.md). The private [registration](market_data/seed_06/registration.json) fixes 124 regime policies plus cash. Use [the complete ledger](market_data/seed_06/ledger.csv) and [the flagged review set](market_data/seed_06/review.csv). Run `python audit_seed06.py` from the workspace root with the archived libraries, checked inputs and local spot references. The registration is immutable. The original source and reporting_fix.json preserve the console serialization correction. `python seed06.py screen` verifies the pinned inputs and regenerates summaries from the existing jobs. Do not register a new design in that directory. The original pre-launch notes below are historical.

## Sequential screen before Round 6

The [sequential engine note](Research/Research/Sequential%20screening%20engine.md) documents the model, diagnostics and known limits. The new path is opt-in. The previous search routines remain idle. Use `python sequential_screen.py PLAN.json NEW_PRIVATE_DIRECTORY` for one declared portfolio. The directory must be new. No loop searches parameters. The original additive simulator cannot reproduce drawdown-dependent decisions.

The bounded integration fixture in check_sequential_screen.py is also a complete example. A minimal plan follows.

```json
{
  "frame": "1h",
  "start": "2021-08-01",
  "until": "2021-08-15",
  "mode": "neural",
  "rules": [
    {
      "symbol": "BTCUSDT",
      "family": "momentum",
      "higher": "4h",
      "regime": "any",
      "venue": {"min_order": 0, "step": 0, "spread_bps": 0},
      "exits": {"stop": 1, "target": 2, "trail": 1, "bars": 4}
    },
    {
      "symbol": "ETHUSDT",
      "family": "spread",
      "peer": "BTCUSDT",
      "venue": {"min_order": 0, "step": 0}
    }
  ]
}
```

- Dates are UTC, with an exclusive end. The reader needs the existing DuckDB installation and verified development-window history. It reads daily completeness from Parquet. The ask snapshot is required for daily EURUSD. The execution frame is shared, with optional higher confirmation per rule. Families are momentum, reversion, breakout, expansion, relative, spread and microstructure. Relative and spread require a same-frame peer. Regime accepts any, volatile, trending or ranging.
- For microstructure set the top-level book field to a CSV path with source, observed, available and value columns. Use timestamped BTCUSDT.imbalance.5 and BTCUSDT.flow.5 or equivalent sources for the symbol. Events must arrive in increasing order per feature. The book cutoff is one second before entry, with a 60-second observation age limit at that cutoff. Candle and label clocks are separate.
- Venue step is in base units, minimum order in quote currency. Zero values indicate a synthetic fractional-order check. Configure from verified venue data before interpreting tradability. Spread is a full width in bp, split symmetrically for non-FX instruments and added to FX buys unless observed asks are available. The tick and fee rules always apply.
- Stop, target and trail are multiples of entry price times the mean relative range of six lagged bars, floored at two ticks relative to the last observed close. A zero trail disables trailing. A gap uses the opening quote. An ambiguous same-bar stop and target uses the stop. Closing updates affect future bars only. Final positions are liquidated. Trades with questionable bars are flagged.
- Optional limits use capital 10000, single 0.20, gross 0.60, cluster 0.30, risk 0.0025, book_risk 0.0075, drawdown 0.10 and correlation 0.75. Exposure and risk are checked at order admission. Positions can move past these limits afterward. The correlation guard uses absolute correlation of up to 32 synchronized completed returns and groups insufficient histories conservatively. Simultaneous orders use symbol order. A drawdown halt blocks entries permanently for that replay and requests liquidation at the next available open. It cannot guarantee a maximum realized loss.
- Sizing modes fixed, capped, frequency and neural share portfolio limits and a $500,000 nominal annual entry budget divided by annual bars. Fixed adds a $500 ceiling. Capped uses available risk capacity. Neural and frequency multiply capacity by 0.25 + 0.75 × P(win) × (1 − 0.5 × P(adverse)). Expected value and R:R are diagnostics. No forecast creates a signal.
- plan.json records inputs and hashes. forecasts.csv and signals.json include rejected signals, with full distributions in JSON. trades.json links fills to signal indices. equity.json stores portfolio marks. summary.json reports realized R:R, profit factor, cumulative return, maximum marked drawdown, annualized UTC daily Sharpe including cash days, signal and rejection counts, costs, and forecast errors. Cash is counted per symbol and excludes occupied bars.
- Run `python -m unittest test_sequential_screen test_pre_seed06 test_seed05 test_timeframes test_session_network test_engine test_parameters`. The separate check_sequential_screen.py checks all 24 series and one fixed two-week plumbing fixture. [Coverage](market_data/pre_seed_06/engine_check/coverage.json), [forecast examples](market_data/pre_seed_06/engine_check/check_2/forecasts.csv) and [fixture diagnostics](market_data/pre_seed_06/engine_check/check_2/summary.json) are private.

## Pre-Round 6 data and capacity audit

[Round 6 readiness](Research/Research/Round%206%20readiness.md) supersedes the original sequential reader and venue defaults. The default checked source hashes the private CSV before use and includes both EURUSD quote sides. Use load_series with source='legacy' only to audit the earlier input. No missing price is interpolated. The old archived files and registered results remain separate.

The new screening plan default is `"venue": "screen"` (also used when omitted). It applies whole AAPL shares, a 1,000-unit EURUSD grid, and the historical BTC/ETH steps with a conservative 10 USDT floor. It blocks unborrowed stock and crypto shorts. Custom venue dictionaries, including the earlier fractional fixture, are research controls. A flagged exit remains in the cash ledger to avoid look-ahead and is ineligible for forecast scoring. Verify exchange reference prices separately. No brokerage or live execution is connected.

- aapl_reference.py reads only required row groups by HTTP range from the pinned monthly source. Use YYYY-MM arguments from 2020-11 through 2021-11. reference_inputs.py downloads the exchange 15m archives, checksums and the daily Apple reference. Raw reference inputs are private and separate from any strategy frame.
- reconcile_screen.py uses the local FX ticks, trading calendars and references to write private 15m through weekly histories. It requires the project DuckDB library. It omits conflicting duplicate minutes, guards FX bid/ask quote silence and writes manifest hashes. Keep the existing private checked snapshots with the timing evidence.
- bench_sequential.py takes a fresh output name under market_data/pre_seed_06. It runs one fixed momentum workload and timing repeats. audit_screen_orders.py and screen_capacity.py use that same name for verification and capacity reporting. These are explicitly offline diagnostic scripts. No Round 6 search has started.

## Optional CPU batch replay

See [Batch replay efficiency](Research/Research/Batch%20replay%20efficiency.md) for measured limits. The Python sequential engine remains the reference. Build once on the target machine with a Rust compiler supporting edition 2024 and Python with NumPy. Keep measured DLLs and source versions with their jobs. Never overwrite an archived build. On a fresh checkout use

```powershell
New-Item -ItemType Directory -Path market_data/pre_seed_06/batch
rustc --edition=2024 --crate-type cdylib -C target-cpu=native -O batch_replay.rs -o market_data/pre_seed_06/batch/replay.dll
rustc --edition=2024 --crate-type cdylib -C target-cpu=native -O schedule_bank.rs -o market_data/pre_seed_06/batch/bank.dll
rustc --edition=2024 --cfg fused --crate-type cdylib -C target-cpu=native -O batch_replay.rs -o market_data/pre_seed_06/batch/fused_v6.dll
python -m unittest test_batch_replay
```

In a fresh private working folder under market_data, a single fixed diagnostic can use plan.json with `{"frame":"1h","rules":[{"symbol":"BTCUSDT","family":"momentum"}]}` and request.json with `{"choices":[{"BTCUSDT":["momentum","any"]}],"count":1,"compact":true}`. From the project root, with the files in market_data/example, run

```powershell
python batch_job.py prepare market_data/example/plan.json market_data/example/tape
python batch_job.py run market_data/example/tape market_data/example/request.json market_data/example/job
python expand_replay.py market_data/example/tape market_data/example/job 0 market_data/example/detail
```

Repeat the identical run command to resume. Use a fresh directory for changed inputs. Supply all symbols in each choice. The default uses the rows directly. An optional odd votes count up to 63 enumerates combinations in lexicographic order and requires a signed margin above half the vote count. The zero-based start and required count bound the range. Neither outcomes nor benchmark results generate choices. Custom ScheduleBank inputs require independent causal checks.

New archives automatically use fused_v6.dll when present. Keep the previous fused.dll and fused_v2.dll for v1 and v2 jobs and the two original libraries for replay and recovery. The job manifest pins the fused binary as well. Existing jobs retain their original execution path. Pass `fused=True` to `schedule_bank.archive` to require this build or `fused=False` for the older path. Python still builds and verifies the forecast tape, packages results and handles restart. Rust streams each vote directly into replay. Single instruments with consecutive open/close events and holds up to four bars reuse unit cash flows. A drawdown halt triggers a full replay of that schedule. Other cases use the general Rust engine. For long-only tapes, the engine caches fills when both budgets cover the absolute venue cap at half initial capital. It checks the equity floor during replay and falls back if breached. Signed masks count rejections and skip occupied bars.

Run `python bench_fused.py` with the original private grid and synthetic archives to verify all 34 doubles and compact checksums. Add `--steady` for 16,384 synthetic rows per eligible cell with last-row recovery. This excludes blocked weekly FX. Use the --rows 65536 option on bench_fused.py for one full shard per eligible cell. Run profile_fused.py to compare worker counts with tapes loaded. Use `python stress_batch.py NEW_FOLDER_NAME` for sustained diagnostics. See [measurements](Research/Research/Batch%20replay%20efficiency.md) for workload-specific rates. The mixed target is now one million individual evaluations/s. The v6 build uses AVX2 when enabled. Use profile_fused.py --light for the separate low-activity checks.

Keep the market data, tape, bank, job files, source and binaries together for reconstruction. The compact index retains six float32 diagnostics, the default retains fourteen. Recover full precision before inspecting a candidate. The existing screen registry and optimization routines are separate. The timing scripts stress_batch.py and bench_batch_grid.py use synthetic decisions for engineering only. batch_capacity.py reads the resulting timing files.
- [Readiness by market and frame](market_data/pre_seed_06/timing_a/readiness.csv), [timing including repeats](market_data/pre_seed_06/timing_a/timing.csv), [order-size checks](market_data/pre_seed_06/timing_a/order_checks.csv), [capacity](market_data/pre_seed_06/timing_a/capacity.json). Add test_screen_readiness to the sequential test command. The new tests require the private checked inputs.

## Independent partitions

To divide a declared request across workers on separate machines, use the same request, validated tape and identical compatible binaries everywhere. Add `--parts 4 --part 0` to the run command for the first of four disjoint ranges. Use indices 0 through 3 once each with the same parent output path. Each writes its own part_000000 directory or corresponding index and keeps the original schedule IDs. Resume with identical flags. Keep the inputs and outputs private. No automatic transfer occurs.

After all part directories are available together, run `python batch_job.py audit-parts market_data/example/tape market_data/example/request.json market_data/example/job --parts 4`. The audit checks the requested ID ranges, shared manifest, bank, build and compact or default file hashes. It does not recompute the full-precision hashes. Use the individual part directory for expansion.
