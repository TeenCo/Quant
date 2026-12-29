import unittest
from replay_reconciled07 import *
from gap_sources07 import DAYS
from rebuild_spot07 import spot_dir

class ReconciliationTests(unittest.TestCase):
    def test_patch(self):
        proof=json.loads((OUT/'spot_proof.json').read_text())
        for file,h in proof.items():self.assertEqual(h,sha(OUT/file))
        patches=pd.read_csv(OUT/'verified_patch.csv')
        self.assertEqual(len(patches),10)
        self.assertEqual(patches.trades.sum(),68502)
        d=pd.read_csv(OUT/'spot_15m.csv')
        for s in ('BTCUSDT','ETHUSDT'):
            bars=pd.read_csv(spot_dir(s,'15m')/'bars.csv').set_index('start')
            subset=d[d.symbol==s].set_index('t')
            self.assertEqual(len(subset),9*96)
            self.assertTrue(bars.trades.gt(0).all())
            self.assertEqual(len(subset[subset.active==0]),94)
            self.assertEqual(len(bars.index.intersection(subset[subset.active==0].index)),0)
            live=subset[subset.active==1]
            np.testing.assert_allclose(bars.loc[live.index,['o','h','l','c','trades']],live[['o','h','l','c','trades']],rtol=0,atol=1e-8)
            for r in patches[patches.symbol==s].itertuples():
                self.assertEqual(bars.loc[r.t,'base'],r.volume)
                self.assertEqual(bars.loc[r.t,'buy_base'],r.buy)
            for f in ('30m','1h','4h','1d','1w'):
                a=pd.read_csv(OUT/f'{s}_{f}'/'bars.csv')
                for r in a[~a.valid].itertuples():
                    self.assertTrue(any(r.start-6*60<=pd.Timestamp(day,tz='UTC').value//60000000000+1439
                                       and r.end>pd.Timestamp(day,tz='UTC').value//60000000000 for day in DAYS))
                for t in live.index[live.candle_disagrees==1]:
                    r=a[(a.start<=t)&(a.end>t)].iloc[0]
                    kids=bars[(bars.index>=r.start)&(bars.index<r.end)]
                    self.assertEqual(r.trades,kids.trades.sum())
                    self.assertEqual(r.c,kids.c.iloc[-1])

    def test_replay(self):
        from reconciled07 import probes,states,digest,exposure
        spec,pol=plan()
        expected=pd.read_csv(OUT/'replayed.csv')
        for key,s,f in spec['cells']:
            runner=ReconciledReplay07(key)
            self.assertEqual(len(runner.names),437)
            x=runner.values
            st=states(runner.tape.bars,runner.eligible,runner.tape.regimes)
            cases=expected[expected.key==key]
            if cases.empty:continue
            r=cases.iloc[0]
            y=next(sig for name,_,sig in probes(x[:,:366],x[:,366:],runner.eligible,st,pol) if name==r.rule)
            scores,flags=runner.execute(y,start=runner.start)
            self.assertEqual(flags[0],r.suspect_trades>0)
            self.assertEqual(scores[0,COLUMNS.index('trades')],r.trades)
            _,tr=runner.engine.execute(y,True)
            self.assertEqual(digest(exposure(tr,y)[0]),r.path_sha)
            with self.assertRaises(ValueError):runner.execute(y,start=runner.start+1)
        with self.assertRaises(ValueError):ReconciledReplay07('21_EURUSD_1w')

    def test_sources(self):
        a=pd.read_csv(OUT/'equity.csv')
        self.assertEqual(len(a),101)
        self.assertEqual(a.reference_present.sum(),100)
        fx=pd.read_csv(OUT/'fx_hours.csv')
        self.assertTrue(fx.hour.is_unique)
        self.assertFalse((fx[['tick','bid','ask']]=='conflict').any().any())
        self.assertTrue(((fx.tick=='match')|((fx.bid==fx.ask)&fx.bid.isin(['match','empty']))).all())

if __name__=='__main__':unittest.main()
