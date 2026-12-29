import unittest
import numpy as np
from session_network import forecast, scores


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(42).normal(size=(80, 5))
        self.ok = np.arange(80) % 4 != 0
        self.a = np.arange(80) % 3 == 0
        self.b = np.arange(80) % 3 == 1

    def test_causality(self):
        p, base, n = forecast(self.x, self.ok, self.a, self.b)
        self.x[41:] *= -1
        self.a[39:] = False
        self.b[39:] = False
        changed = forecast(self.x, self.ok, self.a, self.b)
        for old, new in zip((p, base, n), changed):
            np.testing.assert_array_equal(old[:41], new[:41])

    def test_missing_and_lag(self):
        p, base, n = forecast(self.x, self.ok, self.a, self.b)
        np.testing.assert_array_equal(n[:6], [0,0,0,1,2,3])
        np.testing.assert_allclose(base[3], [.25,.5,.25])
        np.testing.assert_allclose(base[4], [.2,.4,.4])
        np.testing.assert_allclose(p.sum(1), 1)
        self.assertTrue(((p>0)&(p<1)).all())
        self.a[~self.ok] = False
        self.b[~self.ok] = False
        np.testing.assert_array_equal(p,forecast(self.x,self.ok,self.a,self.b)[0])

    def test_side_losses(self):
        p = np.array([.8,.2])
        result = scores(p, np.full(2,.5), np.array([1.,0.]))
        np.testing.assert_allclose(result[:,2:], [[.04,-np.log(.8),.25,np.log(2)]]*2)

    def test_incompatible_labels(self):
        with self.assertRaises(ValueError):
            forecast(self.x, self.ok, self.a, self.a)


if __name__ == '__main__':
    unittest.main()
