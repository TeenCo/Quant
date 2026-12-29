"""Stream bounded execution grids to private CSVs. No adaptive or forward selection."""
from pathlib import Path
import csv
from itertools import product,islice
import json
from parameter_engine import Strategy,Panel,load,quotes,external_csv
import numpy as np

FIELDS=("holding","trailing","stop","target")
METRICS=("net","sharpe","drawdown","trades","profit_factor","fees","slippage","without_best","double_fee_net","consistency")


def batches(axes,base,size=16384):
    if set(axes)-set(FIELDS) or not 1<=size<=100000:
        raise ValueError("Only bounded execution axes may share one signal")
    iterator=product(*(dict.fromkeys(axes.get(k,[getattr(base,k)])) for k in FIELDS))
    while chunk:=list(islice(iterator,size)):
        yield np.array(chunk,float)


def run(plan,output,features=None):
    if set(plan)-{"strategy","axes","first","until","quoted"}:
        raise ValueError("Unknown screen plan fields")
    spec=Strategy.parse(plan["strategy"])
    data={s:load(s,spec.frame) for s in (spec.symbol,*spec.leaders)}
    if plan.get("quoted"):
        data[spec.symbol]=quotes(data[spec.symbol])
    panel=Panel(data,external_csv(features) if features else {})
    output.mkdir(parents=True,exist_ok=False)
    (output/"plan.json").write_text(json.dumps(plan,indent=2))
    with (output/"screen.csv").open("x",newline="") as file:
        writer=csv.writer(file)
        writer.writerow((*FIELDS,*[("sharpe_per_bar" if k=="sharpe" and spec.frame!="1d" else k) for k in METRICS]))
        for x in batches(plan.get("axes",{}),spec):
            y=panel.screen(spec,x,plan.get("first",50),plan.get("until"))
            writer.writerows(np.column_stack([x,y]))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("plan",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--features",type=Path)
    args=parser.parse_args()
    run(json.loads(args.plan.read_text()),args.output,args.features)
