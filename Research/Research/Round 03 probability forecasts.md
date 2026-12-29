# Round 03 probability forecasts

The 2026-12-26 extension to [[Round 03 screening]] asks whether a long or short open-to-close trade would earn positive net dollars on a tradable session. The third outcome is neither. A single distribution per instrument and session keeps those outcomes mutually exclusive. Rules share the forecast and receive scores only on their own trade dates. Their probability columns describe past predictions on those dates. They do not estimate the probability that a strategy has an edge.

## Chronology and scoring

Use the same private daily inputs, November 2020 through November 2021 inclusive UTC, 32-bar feature warmup, fixed position size, fee assumptions and one adverse tick per fill as the original screen. Training and scoring exclude unavailable opens. At session i, only outcomes through i−2 have entered the model. The first 30 eligible observations provide history before scoring begins.

The historical baseline adds one count per class. An eight-unit tanh network adjusts the log frequencies using 45 lagged binary votes scaled to ±1. It updates once per matured observation with fixed step 0.01 and seed 303. No tuning or rule selection used these losses. See [[Supervised loss and calibration]] and [[Forecast evaluation]].

## Session-level evidence

Lower loss is better. Each side is scored as a binary event on every eligible session, independent of how many rules traded. The two sides share the same session. The table counts sessions per side.

|Market|Side|Sessions|Mean forecast|Observed|Brier|Baseline Brier|Log loss|Baseline log loss|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|AAPL|Long|179|47.04%|51.40%|0.253099|0.253417|0.699440|0.700027|
|AAPL|Short|179|51.06%|46.93%|0.250990|0.252255|0.695171|0.697673|
|EURUSD|Long|206|47.01%|45.63%|0.252610|0.250585|0.698411|0.694326|
|EURUSD|Short|206|49.53%|52.43%|0.254146|0.252654|0.701485|0.698477|
|BTCUSDT|Long|332|52.19%|48.80%|0.253259|0.253644|0.699891|0.700597|
|BTCUSDT|Short|332|41.98%|46.39%|0.253458|0.253137|0.700767|0.699941|
|ETHUSDT|Long|332|57.33%|55.12%|0.248977|0.249282|0.691284|0.691841|
|ETHUSDT|Short|332|39.46%|42.47%|0.245931|0.246353|0.685273|0.686080|

Across 2,098 side observations, neural Brier was 0.251269 versus 0.251184 historically. Neural log loss was 0.695924 versus 0.695688. These small differences provide no demonstrated improvement. The window was already used for screening. The 903 retained schedules are selection-biased. FX bid bars omit the ask spread and short execution remains hypothetical. No forecast changed any trading decision. Before any future use as a filter, register a dependence-aware comparison and assess calibration and payoff asymmetry.
