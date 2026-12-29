import unittest
from register_inference07 import DAYS, np, starts, weights, statistics, adjusted, B, LENGTHS


class RegistrationTests(unittest.TestCase):
    def test_calendar_and_scale(self):
        x = np.arange(DAYS,dtype=float)**2
        for n in LENGTHS:
            a = starts(n)[:10]
            a[0,0] = DAYS-1
            w = weights(a,n)
            np.testing.assert_array_equal(w.sum(1),DAYS)
            obs,null = statistics(x[None,:],n,w)
            q,r = divmod(DAYS,n)
            def variance(k):
                return np.var([np.roll(x,-i)[:k].sum() for i in range(DAYS)])
            scale = np.sqrt(q*variance(n)+variance(r))/DAYS
            self.assertAlmostEqual(obs[0],x.mean()/scale)
            for i,row in enumerate(a):
                sample = np.concatenate([np.roll(x,-j)[:n] for j in row])[:DAYS]
                self.assertAlmostEqual(null[0,i],(sample.mean()-x.mean())/scale)

    def test_shared_shards(self):
        x = np.random.default_rng(42).normal(size=(6,DAYS))
        w = weights(starts(14),14)
        o,z = statistics(x,14,w)
        parts = [statistics(piece,14,w)[1].max(0) for piece in np.split(x,3)]
        merged = np.maximum.reduce(parts)
        np.testing.assert_allclose(merged,z.max(0),atol=1e-12)
        np.testing.assert_array_equal(adjusted(o,merged),adjusted(o,z.max(0)))
        self.assertTrue((adjusted(o,merged)>=((z>=o[:,None]).sum(1)+1)/(B+1)).all())

    def test_ties_and_errors(self):
        np.testing.assert_array_equal(adjusted(np.array([0.,1.]),np.zeros(B)),[1.,.0001])
        with self.assertRaises(ValueError):
            adjusted(np.ones(1),np.ones(B-1))
        for value in (0.,.01,np.nan):
            with self.assertRaises(ValueError):
                statistics(np.full((1,DAYS),value),14,weights(starts(14)[:1],14))
