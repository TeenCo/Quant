import unittest
from pathlib import Path
import numpy as np
from parameter_engine import FRAMES,load
from timeframes import load_bars
from pre_seed06 import weights
from seed05_features import KEYS,ROOT


class Retirement(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(FRAMES,('15m','30m','1h','4h','1d','1w'))
        self.assertEqual(len(KEYS),24)
        for f in ('1m','5m'):
            with self.assertRaises(ValueError):
                load('BTCUSDT',f)
            with self.assertRaises(ValueError):
                load_bars(Path(f+'.parquet'))

    def test_population(self):
        with np.load(ROOT/'BTCUSDT_1d.npz') as data:
            d=dict(data)
        w=weights(d)
        self.assertTrue(((0<=w)&(w<=1)).all())
        self.assertTrue((w[~d['ok']]==0).all())
        d['pnl'][:]=0
        np.testing.assert_array_equal(w,weights(d))
