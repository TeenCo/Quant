import json
import sqlite3
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import numpy as np
from research_engine import Market, backtest, generate_mock_candles, rankings, run_engine
from research_engine import assess, select, neighbors, FEE_RATES
from walk_forward import folds


def bars(closes):
    return [dict(row,open=100, close=c, high=max(c,100), low=min(c,100))
            for row,c in zip(generate_mock_candles(len(closes)), closes)]


class EngineTests(unittest.TestCase):
    def test_fill_and_costs(self):
        for direction in (1, -1):
            rows = bars([100]*49 + [100+direction, 100+direction*2])
            r = backtest(Market(rows), ("ma", 2, 15))
            units = 2000 / (100+direction*.01)
            turnover = units * (200+direction*2)
            self.assertAlmostEqual(r["profit"], (units*1.98-turnover*.001)/10000)
            self.assertAlmostEqual(r["slippage"], units*.02)
            self.assertEqual(r["correct"], 1)

    def test_no_trade(self):
        r = backtest(Market(bars([100]*180)), ("breakout", 5, 0))
        self.assertEqual((r["calls"], r["profit"], r["risk"]), (0,0,0))
        self.assertIsNone(r["accuracy"])
        self.assertFalse(any(rankings([r]).values()))

    def test_accuracy_can_lose(self):
        r = backtest(Market(bars([100]*49+[101,101.01,101.02,101.03])),
                     ("ma", 2, 15), fee=.01)
        self.assertEqual(r["accuracy"], 1)
        self.assertLess(r["profit"], 0)
        self.assertAlmostEqual(r["risk"], -r["profit"])

    def test_no_lookahead(self):
        rows = generate_mock_candles(120)
        for rule in [("breakout", 3, 0), ("ma", 5, 20)]:
            signals = Market(rows).signals(rule)
            changed = rows[:80] + [dict(row,close=1,low=1) for row in rows[80:]]
            np.testing.assert_array_equal(signals[:31], Market(changed).signals(rule)[:31])

    def test_development_only(self):
        for field,value in (("timestamp","2021-12-01"),("end_exclusive","2021-12-02"),
                            ("timestamp","2020-10-31"),("symbol","UNKNOWN")):
            rows = generate_mock_candles(100)
            rows[-1 if value!="2020-10-31" else 0][field] = value
            with self.assertRaises(ValueError):
                run_engine(1, data=rows, checkpoint_path=":memory:")
        with self.assertRaises(ValueError):
            Market([dict(timestamp="2021-12-01",symbol="AAPL")])

    def test_metrics_and_fx_tick(self):
        rows = bars([100]*49+[102,101,99])
        for row in rows:
            row["symbol"] = "EURUSD"
        r = backtest(Market(rows), ("ma",2,15), fee=0)
        q = 2000/100.00001
        win, loss = q*.99998, q*1.00002
        returns = np.array([win/10000,-loss/(10000+win)])
        self.assertAlmostEqual(r["profit_factor"],win/loss)
        self.assertAlmostEqual(r["max_drawdown"],-returns[1])
        self.assertAlmostEqual(r["sharpe"],returns.mean()/returns.std(ddof=1)*252**.5)
        self.assertEqual(r["trades"],2)

    def test_resume_and_holdout(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"test.sqlite"
            rows = generate_mock_candles()
            run_engine(13, data=rows, checkpoint_path=path)
            rows[-1]["close"] *= 2
            resumed = run_engine(20, data=rows, checkpoint_path=path)
            fresh = run_engine(20, data=generate_mock_candles(), checkpoint_path=":memory:")
            self.assertEqual(resumed["training"], fresh["training"])
            self.assertLess(fresh["training"][0]["mse_after"], fresh["training"][0]["mse_before"])
            db = sqlite3.connect(path)
            try:
                trials = [json.loads(t) for t, in db.execute(
                    "SELECT result FROM trials WHERE arm='guided' ORDER BY id")]
                self.assertEqual(len({tuple(t["rule"]) for t in trials}), 20)
                self.assertEqual(Counter(t["reason"] for t in trials[10:]),
                                 dict(random=2, score=2, sharpe_per_bar=2, win_share=2, risk=2))
                self.assertEqual(rankings(trials), json.loads(json.dumps(fresh["rankings"]["guided"])))
            finally:
                db.close()
            with self.assertRaises(ValueError):
                run_engine(20, data=rows, fee_rate=0, checkpoint_path=path)
            with self.assertRaises(ValueError):
                run_engine(20, data=rows, direction="short", checkpoint_path=path)

    def test_cash_on_flat_market(self):
        data = bars([100]*240)
        run = run_engine(10, data=data, checkpoint_path=":memory:")
        self.assertEqual(run["selected"], {"guided":None,"random":None})
        ledger = []
        r = backtest(Market(data), None, ledger=ledger)
        self.assertEqual((r["profit"],r["trades"],r["fees"],r["slippage"]), (0,0,0,0))
        self.assertTrue(all(d["equity"] == 10000 for d in ledger))

    def test_costs_by_direction(self):
        for symbol, fee in FEE_RATES.items():
            data = [dict(b,symbol=symbol) for b in generate_mock_candles(250)]
            m = Market(data)
            parts = []
            for direction, sign in (("long",1),("short",-1)):
                ledger = []
                parts.append(backtest(m,("ma",3,16),direction=direction,ledger=ledger))
                self.assertGreater(parts[-1]["trades"],0)
                for i,d in enumerate(ledger,50):
                    if d["side"]:
                        self.assertEqual(d["side"],sign)
                        self.assertAlmostEqual(d["entry"],data[i]["open"]+sign*m.tick)
                        self.assertAlmostEqual(d["exit"],data[i]["close"]-sign*m.tick)
                        self.assertAlmostEqual(d["fees"],fee*abs(d["units"])*(d["entry"]+d["exit"]))
            self.assertAlmostEqual(sum(x["profit"] for x in parts),backtest(m,("ma",3,16))["profit"])

    def test_penalties_and_abstention(self):
        r = dict(eligible=True, profit=.02, trades=50, winning_pnl=400, best_trade=40,
                 risk=.03, sharpe_per_bar=.10, win_share=2/3,rule=("ma",2,15))
        good = assess(r,[r],10000)
        self.assertTrue(good["admissible"])
        for changes in (dict(trades=25),dict(win_share=.55),dict(risk=.06),
                        dict(sharpe_per_bar=.05),dict(best_trade=100)):
            self.assertLess(assess(dict(r,**changes),[r],10000)["score"],good["score"])
        self.assertLess(assess(r,[dict(r,profit=-.01)],10000)["score"],good["score"])
        weak = assess(dict(r,best_trade=210),[r],10000)
        self.assertIsNone(select([weak]))
        self.assertEqual(select([weak,good]),good)
        self.assertEqual(set(neighbors(("breakout",3,0))),{("breakout",4,0),("breakout",3,5)})

    def test_rolling_dates(self):
        data = [dict(b,end_exclusive=b["timestamp"]) for b in generate_mock_candles(395)]
        blocks = list(folds(data))
        self.assertEqual([t[0]["timestamp"] for _,t,_ in blocks],
                         ["2020-11-01","2020-12-01","2021-01-01","2021-02-01","2021-03-01"])
        self.assertEqual([b for _,_,v in blocks for b in v],data[242:])
        data[241]["end_exclusive"]="2021-07-02"
        with self.assertRaises(ValueError):
            next(folds(data))


if __name__ == "__main__":
    unittest.main()
