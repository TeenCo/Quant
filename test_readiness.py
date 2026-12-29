import json
from pathlib import Path
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np
from adaptive_discovery import expression,Discovery,bayesian_ucb
from native_v4 import NativeNetwork
from neural_supervisor import NeuralNetwork
from parameter_engine import Strategy,Condition,Panel
from parameter_search import training_search,walk_forward,vector,OBJECTIVES
from selection_tests import validate,pbo,fdr,deflated
from test_parameters import fixture
from verified_inputs import normalized,replay,calibrate


class InferenceTests(unittest.TestCase):
    def test_known_answers(self):
        np.testing.assert_allclose(fdr([.01,.04,.03],False),[.03,.04,.04])
        np.testing.assert_allclose(fdr([.01,.04,.03]),np.array([.03,.04,.04])*11/6)
        self.assertAlmostEqual(deflated(np.tile([-1.,1.],50),0.,1),.5)
        self.assertEqual(pbo(np.zeros((40,3))),.5)
        data=np.column_stack([np.tile([1.,2.],20),np.tile([-1.,-2.],20)])
        self.assertEqual(pbo(data),0.)

    def test_bootstrap(self):
        rng=np.random.default_rng(42)
        x=rng.normal(.0,.005,(160,6))
        x[:,0]+=.01
        result=validate(x,reps=199)
        self.assertLess(result["global_white_p"],.05)
        self.assertLess(result["global_spa_p"],.05)
        self.assertEqual(result,validate(x,reps=199))
        self.assertGreater(result["dsr"][0],.99)
        self.assertLess(result["loss_probability"],.05)
        zeros=validate(np.zeros((80,3)),reps=99)
        self.assertEqual(zeros["by_q"],[1]*3)
        self.assertIsNone(zeros["global_spa_p"])
        with self.assertRaises(ValueError):
            validate(x,benchmark=np.zeros(12))


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.rows=fixture("ETHUSDT")
        self.p=Panel({"ETHUSDT":self.rows})
        self.s=Strategy("ETHUSDT","long",(Condition("momentum",">",0,10),))

    def test_compact_parity(self):
        for direction in ("long","short"):
            s=replace(self.s,direction=direction,unit="atr")
            terms=[[1,0,0.,0.],[8,1,1.2,2.],[20,0,.5,1.5]]
            m=self.p.screen(s,terms)
            specs=[replace(s,holding=t,trailing=bool(a),stop=b,target=c) for t,a,b,c in terms]
            for (spec,path,_),r in zip(self.p.batches(specs),m,strict=True):
                stats,ledger=self.p.reference(spec)
                np.testing.assert_allclose(path[:,5],[x["equity"] for x in ledger],atol=1e-10)
                np.testing.assert_allclose(r,[stats[k] for k in ("profit","sharpe","risk","trades",
                    "profit_factor","fees","slippage","without_best","double_fee_net","consistency")],atol=1e-10)

    def test_ask(self):
        rows=[dict(b,ask=[b[k]+.05 for k in ("open","high","low","close")],symbol="EURUSD",
                   close=b["close"]) for b in self.rows]
        p=Panel({"EURUSD":rows})
        for side in ("long","short"):
            s=Strategy("EURUSD",side,(Condition("price",">",0),))
            _,ledger=p.execute(s)
            self.assertAlmostEqual(ledger[0]["entry"],rows[50]["open"]+(.05001 if side=="long" else -.00001))
            self.assertAlmostEqual(ledger[0]["exit"],rows[50]["close"]+(-.00001 if side=="long" else .05001))

    def test_network(self):
        opts=dict(encoder=np.asarray,width=96,metrics=OBJECTIVES)
        net,ref=NativeNetwork(**opts),NeuralNetwork(**opts)
        rng=np.random.default_rng(77)
        x=rng.normal(0,.1,(20,96))
        rows=[dict(rule=v,eligible=True,**dict(zip(OBJECTIVES,rng.normal(size=4)))) for v in x]
        ref.fit(rows,epochs=3)
        net.fit(rows,epochs=3)
        np.testing.assert_allclose(ref.predict(x),net.predict(x),atol=1e-10)

    def test_native_filters(self):
        from strategy_methods import smooth
        x=np.array([b["close"] for b in self.rows])
        for kind in ("ema","kalman","median","wavelet","savgol","fourier"):
            for n in (6,11):
                actual=smooth(x,kind,n)
                with patch("native_v4.LIB",Path("nonexistent-library")):
                    old=smooth(x,kind,n)
                np.testing.assert_allclose(actual,old,atol=1e-10)

    def test_discovery(self):
        with self.assertRaises(ValueError):
            expression("open('file')",{})
        x=np.eye(2)
        self.assertGreater(*bayesian_ucb(x,[1.,0.],x))
        specs=[replace(self.s,entry=(Condition("momentum",">",0,k),)) for k in range(3,44)]
        d=Discovery(self.p,vector,42)
        self.assertTrue(d.similar(specs[0],[specs[0]]))
        with tempfile.TemporaryDirectory() as tmp:
            def run():
                return training_search(self.p,specs,"2021-04-25T00:00:00+00:00",Path(tmp)/"test.db",
                                       30,adaptive=True,reps=99)
            result=run()
            self.assertEqual(result,run())
            self.assertTrue(result["generated"])
            self.assertGreater(result["statistics"]["columns"],30)
            self.assertEqual(len(set(r["uid"] for r in result["trials"]["guided"])),30)

    def test_intraday_folds(self):
        data=[]
        for r in fixture("BTCUSDT",395):
            for h in (0,1):
                day=r["timestamp"][:10]
                data.append(dict(r,frame="1h",timestamp=day+f"T0{h}:00:00+00:00",
                                 end_exclusive=day+f"T0{h+1}:00:00+00:00"))
        spy=[(b["timestamp"],100.,101.) for b in data[484::2]]
        s=Strategy("BTCUSDT","long",(Condition("price",">",1e6),),frame="1h")
        with tempfile.TemporaryDirectory() as tmp,patch("benchmark_gate.spy_sessions",return_value=spy):
            r=walk_forward(Panel({"BTCUSDT":data}),[s],tmp,1,range(5),reps=99)
            self.assertEqual(r["conditional_inference"]["observations"],153)
            self.assertFalse(any(r["benchmark_pass"].values()))


class InputTests(unittest.TestCase):
    def setUp(self):
        self.event=dict(observed="2021-03-01T00:00:00Z",published="2021-03-01T00:01:00Z",
                        received="2021-03-01T00:01:01Z",processing_seconds=1)

    def test_release(self):
        r=dict(self.event,kind="macro",source="inflation",value=3.,revision=0,consensus=2.,
               consensus_available="2021-02-28T00:00:00Z")
        a,b=normalized([r])
        self.assertEqual(a["available"],"2021-03-01T00:01:02+00:00")
        self.assertEqual(b["value"],1.)
        with self.assertRaises(ValueError):
            list(normalized([dict(r,consensus_available=r["published"])]))
        q=dict(self.event,kind="option",source="AAPL.id",contract_id="id",underlying_symbol="AAPL",
               bid=2.,ask=3.,right="put",strike=100,underlying=101,expiry="2021-03-31T20:00:00Z")
        self.assertEqual(next(normalized([q]))["value"],2.5)
        with self.assertRaises(ValueError):
            list(normalized([dict(q,bid=5.)]))

    def test_book(self):
        snap=dict(self.event,symbol="ETHUSDT",venue="test",kind="snapshot",id=4,bids=[[99,2],[98,1]],
                  asks=[[100,3]],buy_volume=0,sell_volume=0)
        delta=dict(snap,received="2021-03-01T00:01:02Z",previous_id=4,id=5,kind="delta",
                   bids=[[99,0]],asks=[])
        self.assertEqual(list(replay([snap,delta],1))[-1]["bids"],[(98.,1.)])
        with self.assertRaises(ValueError):
            list(replay([snap,dict(delta,previous_id=2)],1))

    def test_calibration(self):
        f=dict(symbol="AAPL",reference=100,fill=100.01,side="buy",quantity=2,fee=.02)
        data=[dict(f,timestamp=f"2021-0{i}-01T00:00:00Z") for i in [1,2,3,4]]
        model=calibrate(data,"2021-03-01T00:00:00Z",2)
        self.assertAlmostEqual(model["AAPL"]["observed_adverse_ticks"],1.)
        self.assertEqual(model["AAPL"]["evaluation"],2)
