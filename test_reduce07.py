"""Small independent checks of reduction identities and the full sparse FX domain."""
import unittest
from symbolic07 import *
from reduce07 import similar,groups,probes

class ReductionTests(unittest.TestCase):
    def test_witness_full_tape(self):
        report=json.loads((DEST/'projection.json').read_text())
        with (DEST/'witness.csv').open() as fp:records=list(csv.DictReader(fp))
        observed={int(r['state']) for r in records}
        self.assertEqual(observed,set(range(37))-set(report['unused']))
        self.assertEqual(2**len(observed),report['classes'])
        for key in {r['cell'] for r in records}:
            st=np.load(DEST/key/'states.npy')
            t=Tape.load(BATCH/'grid'/key)
            e=Engine(t)
            for r in records:
                if r['cell']!=key:continue
                k,j=int(r['state']),int(r['bar'])
                self.assertEqual(st[j],k)
                self.assertLess(float(r['prior_variation_bound']),999.)
                # Try both extremes of prior congestion with this state off,
                # then admit a single order at the witness bar.
                for other in (0,1):
                    actions=((st>=0)&(st!=k)).astype(np.int8)*other
                    actions[j]=1
                    out,tr=e.execute(actions,True)
                    self.assertEqual(tr[j,1],float(r['quantity']))
                    self.assertGreater(tr[j,1],0.)

    def test_overlap_boundary_and_sign(self):
        a=(1023,1023,10,10)
        b=(511,511,9,9)
        self.assertTrue(similar(a,b))
        self.assertFalse(similar(a,(255,255,8,8)))
        self.assertFalse(similar(a,(1023<<12,1023<<12,10,10)))

    def test_policy_reconstruction(self):
        report=json.loads((DEST/'projection.json').read_text())
        with (DEST/'fx_classes.csv').open() as fp:records=list(csv.DictReader(fp))
        free=report['binary_states']
        self.assertEqual(len(records)*2**len(free),report['classes'])
        self.assertEqual(sum(int(r['fx_aliases']) for r in records)*3**(37-len(report['fx_states'])),3**37)
        self.assertEqual(report['classes'],2**35)
        self.assertEqual(len({r['long'] for r in records}),4096)
        for i in [0,1,2**23,report['classes']-1]:
            x=representative(i,records,free)
            self.assertTrue((x[report['unused']]==0).all())
            self.assertTrue((x>=0).all())
        with self.assertRaises(IndexError):representative(report['classes'],records,free)

    def test_dependence_and_sparse(self):
        names=['a','b','c']
        masks={k:(1<<i,1<<i,32,32) for i,k in enumerate(names)}
        paths={k:dict(dependency='',joint='') for k in names}
        v=np.arange(100,dtype=float)
        results=groups(paths,masks,dict(a=v,b=-v,c=np.zeros(100)))
        self.assertEqual(results['dependency'],1)
        self.assertEqual(results['sparse'],1)
        self.assertEqual(results['combined'],2)
        self.assertAlmostEqual(results['participation_ratio'],1.)
        self.assertAlmostEqual(paths['b']['anchor_corr'],-1.)

    def test_all_fx_assignments(self):
        info=json.loads((DEST/'projection.json').read_text())
        cell=info['fx_cell']
        t=Tape.load(BATCH/'grid'/cell)
        e=Engine(t)
        st=np.load(DEST/cell/'states.npy')
        ids=info['fx_states']
        positions=np.flatnonzero(st>=0)
        code=np.searchsorted(ids,st[positions])
        def actions(words):
            signals=np.zeros((len(words),len(st)),np.int8)
            signals[:,positions]=words[:,code]
            return signals
        binary=(np.arange(2**len(ids))[:,None]>>np.arange(len(ids)))&1
        expected=e.execute(actions(binary))
        compare=[i for i,k in enumerate(COLUMNS) if k not in ('risk_limit','order_minimum','drawdown_reject','short_unavailable')]
        count=3**len(ids)
        for lo in range(0,count,4096):
            row=np.arange(lo,min(lo+4096,count))
            words=(row[:,None]//(3**np.arange(len(ids))))%3-1
            targets=(words==1)@(2**np.arange(len(ids)))
            result=e.execute(actions(words))
            np.testing.assert_array_equal(result[:,compare],expected[targets][:,compare])
        print('Verified all',count,'FX policies',flush=True)

if __name__=='__main__':unittest.main()
