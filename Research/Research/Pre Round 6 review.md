# Pre-Round 6 review

On 2026-12-26 the user retired 1m and 5m after zero positive configurations in their combined 25 billion evaluations. The 15m screen also had zero positives and remains active by scope. These outcomes apply to [[Seed Round 05]] and its execution assumptions. No Round 6 run or optimization took place.

The cleanup removed 40 derived bar files across all dates and 64 Seed 5 caches and component files. Twelve manifests were reconciled. The 747 retained rules, original summary tables and shared raw minutes remain. Earlier eight-frame instructions are historical. The 199 surviving Seed 5 artifacts matched their original hashes and all 24 remaining market and timeframe inputs loaded within November 2020 through November 2021 inclusive UTC.

## What sizing contributed

The pre_seed06.py audit reconstructs the fraction of configurations entering each bar from the four mutually exclusive states. It reconciles mean trades and neural net returns to the original screen across all 48 active market, side and timeframe groups. The controls hold schedules fixed, retain one adverse tick per fill and the original fees, and divide total net P&L by entry notional. The table averages group results equally in basis points. Constant sizing weights each trade equally. The frequency model and neural network share identical range and turnover limits. The cap-only control omits the probability multiplier.

|Frame|Neural|Historical frequency|Constant|Cap only|
|---|---:|---:|---:|---:|
|15m|−11.09|−11.13|−11.13|−11.13|
|30m|−11.15|−11.12|−11.13|−11.13|
|1h|−11.15|−11.14|−11.13|−11.13|
|4h|−11.15|−11.10|−11.13|−11.13|
|1d|−11.93|−11.43|−11.15|−11.15|
|1w|−21.12|−22.35|−11.29|−11.29|

Long and short paths share entry dates, so their equal-weight averages largely cancel underlying price moves. Use the private market_data/pre_seed_06/sizing.csv for side-level results. The neural model exceeded frequency sizing in 20 of 48 groups and had lower Brier error in 4 of 48. Brier uses all available opportunities after 30 matured labels. Sizing uses the entire trading window including warmup predictions. No statistical superiority is established. See [[Forecast evaluation]] and [[Edge validation]].

## Priorities before another screen

1. Reconcile missing minutes and closing prices first. About 93.9% of AAPL 4h entries and all AAPL and EURUSD weekly entries fell on incomplete bars. Use this flag for retrospective sensitivity only. At entry, eventual bar completeness is unknown. The legacy daily data needs separate provenance checks.
2. Compare expected net payoff with probability alone. Estimate win, loss and flat probabilities and conditional magnitudes, with explicit fees, spread and tick assumptions. Keep a chronological baseline and score forecasts before considering their use in sizing.
3. Keep fixed and capped sizing controls. Apply venue-specific minimum orders and quantity increments once verified. Measure rejected orders, cash time and exposure. A drawdown-dependent policy would need sequential simulation because the existing decomposed screen assumes positions independent of account history.
4. Predefine distinct strategy families and independent validation. The original long and short schedules are paired, and repeated parameter variants do not supply independent evidence. Avoid tuning thresholds on this window.
