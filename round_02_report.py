"""Render the verified Round 02 ledger as a workspace report."""
import csv,json
from collections import Counter
from pathlib import Path
from statistics import median
from seed_round_02 import OUT


def read(name):
    with (OUT/name).open(newline="") as src:
        return list(csv.DictReader(src))


def fmt(v,pct=False):
    if v in ("",None):
        return "—"
    return f"{float(v):.2%}" if pct else f"{float(v):.2f}"


def main():
    stats=json.loads((OUT/"audit.json").read_text())
    summary=read("summary.csv")
    runs=read("runs.csv")
    decisions=read("decisions.csv")
    text=["# Seed Round 02 · BTC and ETH daily research","",
          "The search evaluated 1,024,000 distinct parameter configurations in each of five rolling training windows. This means 5,120,000 training scores. Correlated parameters and identical trades can occur. Only the monthly selections reached forward evaluation.","",
          "## Forward results","",
          "July through November 2021. Medians over five seeds, with each metric aggregated independently. Net return covers five months. Sharpe is annualized with 365 daily observations, zero cash yield and inactive days included. Drawdown uses closing equity. Profit factor uses net trades. Cash counts monthly abstentions out of 25, and passes count seeds beating the passive hurdle out of five.","",
          "|Market|Side|Search|Net|Sharpe|Max DD|Trades|PF|Cash|Passes|",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary:
        text.append("|"+"|".join([r["symbol"],r["side"],r["arm"],fmt(r["profit"],True),
                     fmt(r["sharpe"]),fmt(r["risk"],True),str(int(float(r["trades"]))),fmt(r["profit_factor"]),
                     r["cash"],r["beat"]])+"|")
    text+=["","## Robustness and opportunity cost","",
           "Stress tests hold the selected orders fixed. A doubled fee is 20 bp per side with the same one-tick slippage. Removing the best trade subtracts the largest positive net trade independently from each path. The hurdle is 0.50 percentage points above the strongest of cash, the same-direction instrument hold, long SPY and, for shorts, short SPY. At least three seeds must clear it.","",
           "|Market|Side|Arm|Profitable seeds|Range of net returns|Double fees|Exclude best|Passive hurdle|",
           "|---|---|---|---:|---:|---:|---:|---:|"]
    for r in summary:
        vals=[float(p["profit"]) for p in runs if all(p[k]==r[k] for k in ("symbol","side","arm"))]
        text.append("|"+"|".join([r["symbol"],r["side"],r["arm"],r["positive"],
           f"{min(vals):.2%} to {max(vals):.2%}",fmt(r["double_fee_net"],True),fmt(r["without_best"],True),
           fmt(r["required_net"],True)])+"|")
    text+=["","## Selection and evidence","",
           f"Across the 5,120,000 fold evaluations, {stats['eligible']:,} met the trade count and Sharpe requirements and {stats['robust']:,} also remained profitable after each stress. Each month retained one leader per signal template, giving 256 candidates per market and side. The two search methods started from the same training-ranked pool. The random comparison measures second-stage selection, not random draws from the full grid.","",
           "Five seeds (52–56) and two arms each proposed 30 candidates per market, side and fold. The guided arm used the neural objectives and adaptive generators. The random arm drew from the original shortlist. The 6,000 proposals and their neighboring probes are separate from the million-configuration count. The executor could select cash.","",
           f"The 40 aligned paths produced White p = {stats['global_white_p']:.4f}, SPA p = {stats['global_spa_p']:.4f}, CSCV overfitting estimate {stats['pbo']:.2%} and minimum BY-adjusted q = {min(stats['by_q']):.4f} against cash. Resampling used 4,999 stationary bootstrap replicates, mean block length five and eight CSCV blocks. These diagnostics condition on selected forward paths. They cannot correct all earlier experiments or provide independent confirmation of the original screen. The 153-day window cannot meet the separate 200-trade target.","",
           "## Reproducibility","",
           "The [registered grid](registration.json) records the source fingerprints and deterministic ordering of each template and execution variant. Each .npy file indexes template, variant and metric in that order. Monthly pool files link indices to the strategy identifiers in each group report. SQLite databases contain proposals, neighbors and training return paths.","",
           "See [summary](summary.csv), [seed paths](runs.csv), [monthly decisions](decisions.csv), [screen counts](screen_counts.csv) and [audit](audit.json)."]
    (OUT/"report.md").write_text("\n".join(text)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
