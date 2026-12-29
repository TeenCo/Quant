"""Regression checks on the frozen grid, with independent decimal lot arithmetic."""
import unittest
from decimal import Decimal
from quality07 import *
from witness07 import check_cell
from screen_risk import screening_venue

class QualityTests(unittest.TestCase):
    def test_calendar_and_forecasts(self):
        for key,s,f in plan()[0]['cells']:
            t=Tape.load(BATCH/'grid'/key)
            fixed=guarded(t)
            if s not in GRIDS:
                self.assertIs(fixed,t)
                continue
            idx=fixed.bars[:,17].astype(int)
            np.testing.assert_array_equal(fixed.forecasts,t.forecasts[idx])
            np.testing.assert_array_equal(fixed.bars[:,13:],t.bars[idx,13:])
            self.assertTrue(np.all(fixed.bars[:,12]==GRIDS[s]))
            self.assertEqual(len(fixed.events),2*len(idx))
            skipped=fixed.meta['skipped']
            self.assertEqual(len(skipped),{'15m':6,'30m':3,'1h':1}.get(f,0))
            for i in skipped:
                self.assertEqual(t.bars[i,4],t.bars[i,5])
                self.assertNotIn(i,idx)
                self.assertEqual(fixed.bars[np.searchsorted(idx,i),2],1)
            for i in fixed.meta['zero_print_parents']:
                self.assertTrue((fixed.bars[(idx>=i+2)&(idx<=i+14),0]!=0).all())
            # No future quality test at entry on partially traded bars.
            np.testing.assert_array_equal(fixed.bars[:,0]==0,
                (t.bars[idx,0]==0)&np.array([not any(i-14<=j<=i-2 for j in fixed.meta['zero_print_parents']) for i in idx]))

    def test_step_crossing(self):
        for key in ['15_ETHUSDT_4h','22_BTCUSDT_1w','23_ETHUSDT_1w']:
            t=Tape.load(BATCH/'grid'/key)
            x=np.zeros(len(t.bars),np.int8)
            i=1788 if key.startswith('15') else 40
            x[i]=1
            old,tr=Engine(t).execute(x,True)
            self.assertEqual(old['exit_size_failures'],1)
            revised,log=Engine(guarded(t)).execute(x,True)
            self.assertEqual(revised['exit_size_failures'],0)
            self.assertEqual(revised['trades'],1)
            j=np.flatnonzero(log[:,3]).item()
            venue=screening_venue(key.split('_')[1])
            self.assertTrue(venue.allowed(log[i,1],log[j,4],int(t.bars[j,16])-1))
            self.assertLessEqual(log[i,1],tr[i,1])
            self.assertLess(tr[i,1]-log[i,1],venue.step)

    def test_no_phantom_order(self):
        for key in ['06_BTCUSDT_30m','07_ETHUSDT_30m']:
            t=Tape.load(BATCH/'grid'/key)
            fixed=guarded(t)
            x=np.zeros(len(t.bars),np.int8)
            x[fixed.meta['skipped']]=1
            self.assertGreater(Engine(t).execute(x,True)[0]['trades'],0)
            self.assertEqual(Engine(fixed).execute(x[fixed.bars[:,17].astype(int)],True)[0]['trades'],0)

    def test_binary_witnesses(self):
        found={}
        for key in ['06_BTCUSDT_30m','07_ETHUSDT_30m']:
            t=guarded(Tape.load(BATCH/'grid'/key))
            st=np.load(DEST/key/'states.npy')[t.bars[:,17].astype(int)]
            st[t.bars[:,0]!=0]=-1
            check_cell(key,found,t=t,state=st)
            for r in found.values():
                if r['cell']!=key:continue
                k,j=r['state'],r['bar']
                x=((st>=0)&(st!=k)).astype(np.int8)
                x[j]=1
                self.assertEqual(Engine(t).execute(x,True)[1][j,1],r['quantity'])
        self.assertEqual(set(found),set(range(37))-{25,36})

    def test_report(self):
        report=json.loads((OUT/'report.json').read_text())
        self.assertEqual(report['script'],sha(Path('quality07.py')))
        for k,h in report['hashes'].items():
            self.assertEqual(sha(OUT/(k+'.csv')),h)
        errors=records(OUT/'incompatible.csv')
        self.assertEqual(len(errors),313)
        for r in errors:
            self.assertTrue(Decimal(r['quantity'])%Decimal(r['exit_lot']))
            self.assertGreaterEqual(float(r['exit_value']),10)
        guarded_rows=records(OUT/'guarded.csv')
        self.assertTrue(all(float(r['exit_size_failures'])==0 for r in guarded_rows))
        self.assertEqual(sum(r['quality']=='review' for r in guarded_rows),report['guarded']['flagged'])
        self.assertEqual(len(records(OUT/'links.csv')),22905)

    def test_batch_entry_point(self):
        from replay07 import Replay07, COLUMNS
        spec,pol=plan()
        paths={(r['cell'],r['rule']):r for r in records(OUT/'guarded.csv')}
        links={(r['cell'],r['rule']):r['guarded'] for r in records(OUT/'links.csv')}
        with self.assertRaises(ValueError):Replay07('21_EURUSD_1w')
        for key,s,f in spec['cells']:
            runner=Replay07(key)
            a,v=read(s,f,spec['dependencies'])
            st=np.load(DEST/key/'states.npy')
            batch=[]
            def verify():
                values,mask=runner.execute(np.stack([x for name,x in batch]))
                for (name,_),row,flag in zip(batch,values,mask,strict=True):
                    target=paths.get((key,links[key,name]))
                    if target is None:
                        self.assertEqual(row[COLUMNS.index('trades')],0)
                        self.assertFalse(flag)
                        continue
                    self.assertEqual(flag,target['quality']=='review')
                    for col in ('trades','suspect_trades','exit_size_failures','net','fees','tick_cost','cash','drawdown'):
                        self.assertEqual(row[COLUMNS.index(col)],float(target[col]),(key,name,col))
                batch.clear()
            for name,valid,x in probes(a['values'],v,a['eligible'],st,pol):
                if valid.any():batch.append((name,x))
                if len(batch)==128:verify()
            if batch:verify()

if __name__=='__main__':unittest.main()
