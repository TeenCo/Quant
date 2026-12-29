import unittest
from dataclasses import replace
from pathlib import Path
import tempfile
import json
from unittest.mock import patch
import numpy as np
from parameter_engine import Strategy, Condition, Panel, load, seconds, grid, book_stream
from strategy_methods import FILTERS, MODELS, book_features
from parameter_search import training_search, OBJECTIVES, walk_forward, research_targets
from research_engine import Market,backtest


def fixture(symbol, count=180):
    rng=np.random.default_rng(42 if symbol=="BTCUSDT" else 45)
    data=[]
    for i in range(count):
        day=str(np.datetime64("2020-11-01")+i)
        end=str(np.datetime64("2020-11-01")+i+1)
        o=100+np.sin(i/7)*4
        c=o+rng.normal()
        data.append(dict(timestamp=day+"T00:00:00+00:00",end_exclusive=end+"T00:00:00+00:00",
                         symbol=symbol,frame="1d",open=o,high=max(o,c)+.2,low=min(o,c)-.2,close=c))
    return data


class Parameters(unittest.TestCase):
    def setUp(self):
        self.bars={s:fixture(s) for s in ("BTCUSDT","ETHUSDT")}
        self.panel=Panel(self.bars)
        self.s=Strategy("ETHUSDT","long",(Condition("momentum",">",-1,7),),leaders=("BTCUSDT",))

    def test_v3_equivalence(self):
        for symbol in ("AAPL","BTCUSDT","ETHUSDT","EURUSD"):
            data=load(symbol,"1d")[:160]
            panel=Panel({symbol:data})
            for side in ("long","short"):
                s=Strategy(symbol,side,(Condition("ma",">" if side=="long" else "<",0,15,fast=2),))
                result,_=panel.execute(s)
                baseline=backtest(Market(data),("ma",2,15),direction=side)
                for k in ("trades","profit","fees","slippage","risk","sharpe","profit_factor","accuracy","consistency"):
                    self.assertAlmostEqual(result[k],baseline[k],places=9,msg=(symbol,side,k))

    def test_no_future_filters(self):
        changed=Panel({k:rows[:100]+[dict(b,close=b["close"]*2) for b in rows[100:]]
                       for k,rows in self.bars.items()})
        for method in FILTERS:
            s=replace(self.s,noise=method,entry=(Condition("momentum",">",0),))
            np.testing.assert_array_equal(self.panel.prepare(s)[0][:100],changed.prepare(s)[0][:100])

    def test_scenarios(self):
        for model in MODELS[1:]:
            s=replace(self.s,simulation=model,history=15,paths=64,horizon=3,stop=30,target=40)
            f=self.panel.prepare(s)[3]
            self.assertTrue(f)
            self.assertEqual(f,self.panel.prepare(s)[3])
            for v in f.values():
                self.assertAlmostEqual(v["target_first"]+v["stop_first"]+v["neither"],1.)
                self.assertLessEqual(v["up"]+v["down"],1.)

    def test_release_lag(self):
        c=Condition("macro",">",0,source="surprise",delay=1)
        s=replace(self.s,entry=(c,))
        with self.assertRaises(ValueError):
            self.panel.prepare(s)
        available=seconds(self.bars["ETHUSDT"][60]["end_exclusive"])+1
        panel=Panel(self.bars,{"surprise":[(available,1.)]})
        mask=panel.prepare(s)[0]
        self.assertEqual(np.flatnonzero(mask).tolist(),[62,63,64,65])

    def test_multibar(self):
        result,days=self.panel.execute(replace(self.s,holding=5),until=62)
        self.assertEqual(result["trades"],3)
        self.assertEqual([i for i,d in enumerate(days) if d["exit"]],[4,9,11])
        self.assertAlmostEqual(result["profit"],days[-1]["equity"]/10000-1)
        _,days=self.panel.execute(replace(self.s,holding=5,exit=self.s.entry),until=62)
        self.assertEqual(days[1]["reason"],"signal")

    def test_level2(self):
        book=book_features([(100,5)],[(101,2)],[(100,4)],[(102,3)],10,1,1)
        self.assertAlmostEqual(book["imbalance"],3/7)
        self.assertEqual(book["spread_change"],-.5)
        with self.assertRaises(ValueError):
            book_features([(100,5)],[(99,2)],[(100,4)],[(102,3)],10,1,1)
        ticks=[dict(symbol="BTCUSDT",observed=r["timestamp"],available=r["end_exclusive"],
                    bids=[(100,5)],asks=[(101,2)],buy_volume=10,sell_volume=1)
               for r in self.bars["BTCUSDT"][:4]]
        ticks[2]["reset"]=True
        self.assertEqual(len(list(book_stream(ticks,[1]))),12)
        ticks[3]["available"]="2025-07-01T00:00:00+00:00"
        with self.assertRaises(ValueError):
            list(book_stream(ticks,[1]))

    def test_trailing_stop(self):
        rows=fixture("ETHUSDT",53)
        rows[50].update(open=100,high=104,low=100,close=103)
        rows[51].update(open=103,high=103,low=101,close=102)
        s=replace(self.s,leaders=(),trailing=True,stop=100,holding=5)
        _,days=Panel({"ETHUSDT":rows}).execute(s)
        self.assertEqual(days[1]["reason"],"stop")
        self.assertAlmostEqual(days[1]["exit"],103-100.01*.01-.01)

    def test_search_resume(self):
        template=dict(symbol="ETHUSDT",direction="long",entry=[dict(signal="momentum",op=">",threshold=0)])
        candidates=list(grid(template,{"entry.0.lookback":range(3,18)}))
        with tempfile.TemporaryDirectory() as tmp:
            def search(n):
                return training_search(self.panel,candidates,"2021-04-15T00:00:00+00:00",Path(tmp)/"test.sqlite",n)
            first=search(10)
            resumed=search(15)
            self.assertEqual(first["trials"]["guided"],resumed["trials"]["guided"][:10])
            self.assertEqual(set(resumed["leaderboards"]["guided"]),set(OBJECTIVES))
            self.assertEqual(len(set(r["uid"] for r in resumed["trials"]["guided"])),15)
            self.assertEqual(resumed,search(15))

    def test_all_regimes_and_conditions(self):
        for regime in ("trending","ranging","volatile","quiet"):
            self.assertEqual(len(self.panel.prepare(replace(self.s,regime=regime))[0]),180)
        for k in ("reversal","ma","sma_gap","rsi","breakout","volatility","vol_percentile",
                  "compression","expansion","seasonality","lead_lag","relative_value","stat_arb",
                  "decay","interaction","acceleration","atr","price"):
            for mode in ("raw","percentile"):
                self.panel.prepare(replace(self.s,entry=(Condition(k,">",0,scale=mode),)))

    def test_examples(self):
        for path in Path("parameters").glob("*.json"):
            p=json.loads(path.read_text())
            specs=list(grid(p["strategy"],p.get("axes",{})))
            self.assertTrue(specs)
            if path.stem=="components":
                self.assertEqual(len(specs),12)
                self.panel.execute(specs[0])
        strategy=Strategy.parse(json.loads(Path("parameters/eurusd.json").read_text())["strategy"])
        rows=fixture("EURUSD",240)
        with self.assertRaisesRegex(ValueError,"US10Y"):
            Panel({"EURUSD":rows}).prepare(strategy)
        release=[(seconds(r["end_exclusive"]),5.-i*.01) for i,r in enumerate(rows)]
        panel=Panel({"EURUSD":rows},{"US10Y":release})
        panel.execute(strategy,200)

    def test_rolling_synthetic_only(self):
        bars=fixture("BTCUSDT",395)
        panel=Panel({"BTCUSDT":bars})
        spec=Strategy("BTCUSDT","long",(Condition("momentum",">",10.),))
        spy=[(b["timestamp"],100.,101.) for b in bars[242:]]
        with tempfile.TemporaryDirectory() as tmp,patch("benchmark_gate.spy_sessions",return_value=spy):
            report=walk_forward(panel,[spec],tmp,1,range(5))
            self.assertFalse(any(report["benchmark_pass"].values()))
            self.assertEqual(len(report["paths"]),10)
            self.assertTrue(all(x["trades"]==0 and len(x["choices"])==5 for x in report["paths"]))
            self.assertFalse(research_targets(report["paths"][0])["all_pass"])
            for b in bars:
                b.update(high=b["open"]*1.03,low=b["open"]*.98,close=b["open"]*1.01)
            spec=replace(spec,entry=(Condition("momentum",">",-1.),))
            active=walk_forward(Panel({"BTCUSDT":bars}),[spec],Path(tmp)/"active",1,range(5))
            self.assertTrue(all(x["trades"]==153 for x in active["paths"]))


if __name__=="__main__":
    unittest.main()
