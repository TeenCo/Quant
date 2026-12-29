import csv,unittest
import numpy as np
from features07_flow import (NAMES,IDS,V,G,Prepared,ROOT,SYMBOLS,FRAMES,base,read,quote_stats,
                             for_tape,source,volume)

class FlowTests(unittest.TestCase):
    def test_microstructure(self):
        q=np.array([(1000,100,102,2,2),(1000,100,104,1,3),(2000,102,104,1,2)],
          dtype=[('ms','i8'),('bid','i4'),('ask','i4'),('bid_volume','f4'),('ask_volume','f4')])
        stats=quote_stats(q,302000)
        self.assertAlmostEqual(stats[0],.5)
        self.assertAlmostEqual(stats[6],(4+300*2)/301e5)
        self.assertAlmostEqual(stats[10],1.)
        self.assertAlmostEqual(stats[18],(104+102*2)/3e5)
        self.assertAlmostEqual(stats[-1],2)
        self.assertTrue(np.isnan(quote_stats(q[:1],2000)[0]))
        with self.assertRaises(AssertionError):quote_stats(q,2000)

    def test_coverage(self):
        dep=base.dependencies()
        self.assertEqual(len(set(IDS)),437)
        self.assertEqual(len(set(NAMES)),437)
        with (ROOT/'coverage.csv').open() as fp:records=list(csv.DictReader(fp))
        self.assertEqual([r['feature'] for r in records],NAMES)
        self.assertTrue(all(int(r['total_valid'])>0 for r in records))
        for s in SYMBOLS:
            for f in FRAMES:
                a,z=read(s,f,dep)
                self.assertFalse(np.isinf(z).any())
                self.assertFalse(np.isfinite(z[:14]).any())
                if (s,f)==('EURUSD','1w'):self.assertFalse(np.isfinite(z).any())
                for k,name in enumerate(V):
                    n=np.count_nonzero(a['eligible']&np.isfinite(z[:,k]))
                    self.assertEqual(n,int(records[k+366][s+'_'+f]))
                    if (s=='EURUSD')!=(name in G['V05']+G['V06']):self.assertEqual(n,0)
                    if s=='AAPL' and name in G['V04']:self.assertEqual(n,0)

    def test_volume_and_clock(self):
        s='BTCUSDT'
        f='1h'
        d=Prepared(s).observed(f)
        b=source(s,f)
        before=volume(s,f,d,b)
        stop=400
        altered=d.copy()
        altered.loc[stop-1:,'base']*=2
        after=volume(s,f,altered,b)
        np.testing.assert_array_equal(before.iloc[:stop-1],after.iloc[:stop-1])
        from screen_tape import Tape,ROOT as cache
        t=Tape.load(cache/'grid'/'10_BTCUSDT_1h')
        a,valid=for_tape(t,['close','base volume','rolling VWAP','signed taker flow','bid size'])
        self.assertFalse(valid[:,4].any())
        j=np.flatnonzero(valid[:,:4].all(axis=1))
        self.assertGreater(len(j),100)
        np.testing.assert_allclose(a[j,1],d.base.iloc[j-2])
        np.testing.assert_allclose(a[j,2],(d.quote.rolling(12).sum()/d.base.rolling(12).sum()).iloc[j-2])
        np.testing.assert_allclose(a[j,3],(2*d.buy_base-d.base).iloc[j-2])
        self.assertGreater(np.nanmax(abs(before['base volume']-after['base volume'])),0)

    def test_fx_cutoff(self):
        p=Prepared('EURUSD')
        x=p.observed('1h')
        a,v=read('EURUSD','1h')
        j=np.flatnonzero(np.isfinite(v[:,V.index('update count')]))
        np.testing.assert_array_equal(v[j,V.index('update count')],x.updates.iloc[j-2])
        for i in j[::137]:
            row=x.iloc[i-2]
            q=p.quote_slice(int(row.event_start),int(row.event_stop))
            self.assertLess(q['ms'][-1],a['cutoff_s'][i]*1000)
            self.assertAlmostEqual(v[i,V.index('median spread')],np.median(q['ask']-q['bid'])/1e5)
            self.assertAlmostEqual(v[i,V.index('size imbalance')],
                (row.bid_size-row.ask_size)/(row.bid_size+row.ask_size),places=6)

if __name__=='__main__':unittest.main()
