"""Private-data integration and temporal integrity checks, no strategy screen."""
import csv,unittest
from unittest.mock import patch
import numpy as np
from features07 import (NAMES,IDS,DEST,dependencies,read,decision_matrix,source,eligibility,
                        SYMBOLS,FRAMES,for_tape,GROUPS)
from screen_tape import Tape,ROOT
from inputs07 import Prepared

class FeatureTests(unittest.TestCase):
    def test_all_artifacts(self):
        dep=dependencies()
        counts=np.zeros(366,dtype='int64')
        self.assertEqual(len(set(IDS)),366)
        self.assertEqual(len(set(NAMES)),366)
        total=0
        for s in SYMBOLS:
            for f in FRAMES:
                a=read(s,f,dep=dep)
                b=source(s,f)
                np.testing.assert_array_equal(a['eligible'],eligibility(b)&b.available)
                np.testing.assert_array_equal(a['start_s'],b.start*60)
                np.testing.assert_array_equal(a['cutoff_s'][2:],b.end.iloc[:-2]*60)
                self.assertTrue((a['cutoff_s']<a['start_s']).all())
                self.assertEqual(a['values'].shape,(len(b),366))
                total+=int(a['eligible'].sum())
                for i in range(0,len(b),2048):
                    seg=slice(i,i+2048)
                    mask=np.unpackbits(a['valid'][seg],axis=1,bitorder='little',count=366).astype(bool)
                    self.assertFalse(np.isinf(a['values'][seg]).any())
                    np.testing.assert_array_equal(mask,np.isfinite(a['values'][seg]))
                    counts+=np.sum(mask&a['eligible'][seg,None],axis=0)
                    if s!='EURUSD':self.assertFalse(mask[:,-13:].any())
                    if f=='15m':self.assertFalse(mask[:,[NAMES.index(n) for n in GROUPS['T05']]].any())
                    if f=='1w':self.assertFalse(mask[:,[NAMES.index(n) for n in GROUPS['T04']]].any())
                if (s,f)==('EURUSD','1w'):self.assertFalse(np.isfinite(a['values']).any())
        self.assertEqual(total,190370)
        self.assertTrue((counts>0).all())
        with (DEST/'coverage.csv').open() as fp:
            records=list(csv.DictReader(fp))
        np.testing.assert_array_equal(counts,[int(r['total_valid']) for r in records])
        self.assertEqual(NAMES,[r['feature'] for r in records])

    def test_timing_and_formulas(self):
        t=Tape.load(ROOT/'grid'/'10_BTCUSDT_1h')
        names=['close','cumulative return','upper wick length','price ratio','UTC hour','fast stochastic K','Williams percent R']
        a,mask=for_tape(t,names)
        b=source('BTCUSDT','1h')
        p=source('ETHUSDT','1h').set_index('start')
        j=np.flatnonzero(mask.all(axis=1))
        self.assertGreater(len(j),100)
        x=b.iloc[j-2]
        np.testing.assert_allclose(a[j,0],x.c)
        np.testing.assert_allclose(a[j,1],x.c.to_numpy()/b.c.to_numpy()[j-14]-1,atol=1e-12)
        np.testing.assert_allclose(a[j,2],x.h-np.maximum(x.c,x.o))
        np.testing.assert_allclose(a[j,3],x.c.to_numpy()/p.loc[x.start,'c'].to_numpy())
        np.testing.assert_array_equal(a[j,4],b.start.iloc[j]//60%24)
        np.testing.assert_allclose(a[j,5]-100,a[j,6])

    def test_future_and_embargo(self):
        # Alter every target and peer observation later than the legal cutoff.
        for s,f,n in [('EURUSD','1h',450),('AAPL','1d',170),('BTCUSDT','4h',300)]:
            b=source(s,f).iloc[:n].copy()
            i=n-40
            cutoff=b.end.iloc[i-2]
            def changed(sym,frame):
                t=source(sym,frame).copy()
                cols=[k for k in ('o','h','l','c','ao','ah','al','ac') if k in t]
                t.loc[t.end>cutoff,cols]*=1.13
                return t
            original,_=decision_matrix(s,f,b)
            with patch('features07_context.source',changed),patch('features07.source',changed):
                updated,_=decision_matrix(s,f,changed(s,f).iloc[:n].copy())
            self.assertTrue(np.isfinite(original[:i+1]).any())
            np.testing.assert_allclose(original[:i+1],updated[:i+1],rtol=0,atol=0,equal_nan=True)
            self.assertTrue(np.nanmax(abs(original-updated))>0)

    def test_raw_alignment(self):
        for s,k in [('AAPL','shares'),('BTCUSDT','base'),('ETHUSDT','buy_base'),('EURUSD','updates')]:
            p=Prepared(s)
            b=p.observed('1h')
            x=p.at_decisions('1h')
            ok=x[k].notna()
            self.assertTrue(ok.any())
            np.testing.assert_array_equal(x.loc[ok,k],b[k].shift(2)[ok])
        self.assertFalse(p.at_decisions('1w').notna().any().any())
        boundary=p.edges[1]
        q=p.quote_slice(boundary-1,boundary+1)
        self.assertEqual(len(q),2)
        self.assertLessEqual(q['ms'][0],q['ms'][1])

if __name__=='__main__':unittest.main()

