# Round 7 results

The authorized v1 screen completed on 2026-12-26. No trial met all nine adjusted statistical checks before applying the quality veto. All 23 passive holds were flagged, so every trial also had a quality veto. Interpret the results descriptively. The calculation used the frozen clocks with the 34 unresolved mark occurrences documented in [[Round 7 driver verification]]. Finite stale prices can enter the joint bootstrap maxima and affect other cells. The repeated development window also limits independent inference. No tuning, ranking, winner selection or revised registration occurred.

## Coverage and audit

[[Round 7 execution plan]] covered 6,718 rules across 23 cells from November 2020 through November 2021 inclusive UTC. AAPL, BTCUSDT, ETHUSDT and EURUSD used the corrected grid with weekly FX blocked and 1m and 5m retired. All 154,514 planned trials ran in neural and fixed modes. There were 23 cached passive benchmarks, 621 replay shards and 1,863 null shards. The driver charged 1,590.969 seconds and used 1,459,299,662 bytes. A separate read-only audit checked the receipts, marker hashes, rule and trial ordering, all compounded daily returns, zero exit-size failures, pooled maxima and adjusted values. See round07_report.py and ENGINE.md.

[[Round 7 inference registration]] specified 463,542 paired comparisons per block length. At each length 183,618 comparisons covering 61,206 trials qualified for computation. The primary panel also retained 37,608 unsupported, 156,042 cash and 86,274 sparse comparison slots. The 9,999 shared draws per length used 14 days for the primary test and 7 and 28 days for sensitivity. None of the trials met the 5% single-step maxT threshold against cash, passive long and fixed sizing at all three lengths. This describes the v1 calculation only. It cannot establish the absence of an edge.

## Active replay medians

Each row uses the active trials of its own mode, including aliases. The populations differ. These figures do not estimate a paired sizing effect. Each account started at $10,000. Each buy and sale incurred one adverse tick, 0.01 for AAPL and crypto or 0.00001 for FX, plus per-side fees of 1 bp for AAPL, 10 bp for crypto and 0.35 bp for FX. FX also used bid and ask.

| Measure | Neural | Fixed |
|---|---:|---:|
| Active trials | 89,964 | 100,564 |
| Active trials with suspect trades | 74,250 | 87,887 |
| Cumulative net | −0.0632% | −0.3265% |
| Annualized Sharpe | −0.440 | −0.949 |
| Maximum drawdown | 0.6326% | 1.0392% |
| Trades | 75 | 380 |
| Profit factor | 0.808 | 0.779 |
| Defined profit factors | 82,527 | 93,173 |
| Cash decisions | 527 | 1,094 |
| Fees | $11.65 | $42.47 |
| Tick cost | $0.06 | $0.21 |

Across all trials including inactive cases, median cumulative net was zero in both modes. Neural execution produced 65,237 distinct active within-cell trade histories and 72,918,367 trade occurrences across trial IDs. Fixed execution produced 163,786,607 trade occurrences. Repeated occurrences do not represent independent observations. Preserve the archive. Review missing marks prospectively before relying on any further family inference.
