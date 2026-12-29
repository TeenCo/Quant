import unittest
import round10 as r
from round10 import np, family as f


class RoundTen(unittest.TestCase):
    def test_design(self):
        rules,parts = r.design(r.json.loads((r.DIR/'manifest.json').read_bytes())['cells'])
        self.assertEqual(len(rules.triples),5000000)
        self.assertEqual(parts[-1]['trial_stop'],10000000)
        self.assertEqual(len(parts),23*1699)
        for p in parts:
            i = p['trial_start']
            self.assertEqual(i%2,0)
            a,b = rules[i:i+2]
            self.assertEqual({**a,'rule':b['rule'],'direction':-1},b)

    def test_pooled(self):
        rng = np.random.default_rng(42)
        jobs = [(k,f.weights(f.starts(k),k),r.Reducer()) for k in f.LENGTHS]
        panels = [dict(x=rng.normal(size=(6,395)),status=np.full(6,i%2,'u1'),
                       gains=np.ones((2,3)),veto=np.ones(2,bool),source=str(i)) for i in range(3)]
        results = []
        for subset in (panels[:2],panels[2:]):
            data = r.reduce_group(subset,jobs)
            results.append(r.checked(data,[dict(contrasts=6)]*len(subset),[a['source'] for a in subset]))
        maxima = np.maximum.reduce([z['maximum'] for z in results])
        for i,(k,w,_) in enumerate(jobs):
            expected = np.maximum.reduce([f.reduce_part(a,k,w)['maximum'] for a in panels])
            np.testing.assert_array_equal(maxima[i],expected)
        for z in results:
            p,passed,good = r.adjusted_group(z,maxima)
            self.assertFalse(good.any())
            self.assertTrue((p[z['status']!=0]==1).all())
            for i,m in enumerate(maxima):
                for j in np.flatnonzero(z['status'][i]==0):
                    self.assertEqual(p[i,j],(1+(m>=z['observed'][i,j]).sum())/10000)
