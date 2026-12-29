import unittest
from interruptions07 import *
from reconciled07 import tape

class Attribution(unittest.TestCase):
    def test_baseline(self):
        d=pd.read_csv(OUT/'basis.csv',float_precision='round_trip')
        daily=checked('AAPL','1d')
        np.testing.assert_array_equal(d.day,pd.to_datetime(daily.start,unit='m').dt.strftime('%Y-%m-%d'))
        self.assertEqual(len(d),272)
        self.assertEqual(d.common.iloc[1:].sum(),102175)
        self.assertEqual((d.cash>0).sum(),5)
        np.testing.assert_allclose(d.factor.iloc[1:].to_numpy(),d.factor.iloc[:-1].to_numpy()*
            (1-d.cash.iloc[1:].to_numpy()/daily.c.iloc[:-1].to_numpy()),rtol=0,atol=1e-14)
        self.assertLess(d.residual_bp.abs().max(),1.4)
        a=pd.read_csv(OUT/'aapl_disputes.csv')
        self.assertEqual(len(a),101)
        self.assertEqual(a.reference.sum(),100)
        self.assertEqual((a.rows==0).sum(),79)

    def test_reopening(self):
        tr=np.zeros((4,8))
        tr[1,3]=tr[3,3]=1
        tr[1,7],tr[3,7]=0,3
        self.assertEqual(attribute(tr,np.array([0,1,0,1]),{1:['reopening'],3:['reopening']}),
                         {'held_across_break':1,'entry_after_break':1})
        self.assertEqual(len(events()),18)
        for s in ('ETHUSDT','BTCUSDT'):
            bars=pd.read_csv(spot_dir(s,'15m')/'bars.csv').set_index('start')
            self.assertTrue(bars.loc[26809290,'complete'])
            self.assertFalse(bars.loc[26809305,'complete'])

    def test_ledger(self):
        summary=json.loads((OUT/'attribution.json').read_text())
        for p,h in summary['hashes'].items():self.assertEqual(sha(OUT/p),h)
        a=pd.read_csv(OUT/'path_causes.csv')
        d=pd.read_csv(OUT/'replayed.csv')
        same=a.merge(d,on=['key','rule','path_sha'],validate='one_to_one')
        self.assertEqual(len(same),len(d))
        self.assertTrue((same.suspect==same.suspect_trades).all())
        self.assertTrue(((same.category=='clear')==(same.suspect==0)).all())
        before=pd.read_csv(OUT/'before_attribution'/'replayed.csv')
        pd.testing.assert_frame_equal(before,d)
        self.assertEqual(set(a.category),{'clear','exchange_interruption','quote_availability','source_issue'})

    def test_review_interface(self):
        for key in ['06_BTCUSDT_30m','16_AAPL_1d','17_EURUSD_1d']:
            r=ReconciledReplay07(key)
            x=np.ones(len(r.start),np.int8)
            counts=r.review_causes(x,start=r.start)
            rows,mask=r.execute(x,start=r.start)
            self.assertEqual(bool(counts),mask[0])
            self.assertEqual(rows[0,16],sum(counts.values()))
if __name__=='__main__':unittest.main()
