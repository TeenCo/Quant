"""Small invented tapes. Full-output validation is separate."""
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from round07_turbo import split_bounds  # Set the registered BLAS thread count before NumPy loads.
from test_round07_driver import toy
from round07_generator import catalogue
from round07_account import replay
from round07_single import Single,Panels,np
import round07_blocks as blocks


class SingleCell(unittest.TestCase):
    def test_snapshot(self):
        import round07_cached as cache
        import io
        raw = cache.snapshot()
        arrays = cache.load()
        self.assertEqual(len(raw),len(arrays))
        for name,a in arrays.items():
            saved = np.load(io.BytesIO(raw[name+'.npy']),allow_pickle=False)
            self.assertEqual((a.dtype,a.shape),(saved.dtype,saved.shape))
            self.assertTrue(saved.tobytes()==a.tobytes())

    def test_verified_store(self):
        import tempfile
        import json
        from pathlib import Path
        from round07_stream import VerifiedStore
        from round07_guard import Guard
        from test_round07_driver import LIMITS
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            guard = Guard(root,LIMITS,'fixture')
            try:
                store = VerifiedStore(guard)
                name = 'null_14_0'
                from round07_stream import REFERENCE
                data = (REFERENCE/name).read_bytes()
                store.commit(name,data)
                self.assertEqual(store.read(name),data)
                (root/name).write_bytes(data[:-1])
                with self.assertRaises(ValueError):
                    store.read(name)
            finally:
                guard.close()

    def compare(self,cell):
        rules = list(catalogue())
        runner,fixed,causes,st = cell
        runner.values = np.sin(np.arange(len(st)))[:,None]
        runner.values[::7] = np.nan
        sample = rules[:5]+rules[4096:4102]
        reference = replay(cell,sample)
        chosen = Single()
        actual = chosen(cell,sample)
        for k in reference:
            self.assertTrue(reference[k].tobytes()==actual[k].tobytes(),k)
        return chosen

    def test_long_and_flags(self):
        self.compare(toy('b'))

    def test_both_directions(self):
        cell = toy('a')
        cell[0].tape.terms[0,9] = 0
        self.compare(cell)

    def test_never_trades(self):
        cell = toy('a')
        cell[0].tape.terms[0,6] = 1e9
        result = self.compare(cell)
        self.assertTrue(all(x is not None for x in result.flat))

    def test_reject_bad_clock(self):
        cell = toy('a')
        cell[0].tape.events[0,0] = 99
        with self.assertRaises(ValueError):
            Single().prepare(*cell[:2])

    def test_split_and_cache(self):
        data = dict(x=np.random.default_rng(42).normal(size=(140,395)),
                    status=np.zeros(140,'u1'),source='test')
        data['status'][0:3] = 3
        cache = Panels()
        with patch('round07_single.checked_panel',return_value=data) as original:
            cache(None,dict(shard=8))
            recycled = cache(None,dict(shard=8))
            original.assert_called_once()
        with ThreadPoolExecutor(1) as pool:
            parallel = split_bounds(pool,blocks.kernel())
            for length in blocks.LENGTHS:
                w = blocks.weights(blocks.starts(length),length)
                baseline = blocks.dense(data,length,w)
                with patch.object(blocks,'kernel',lambda:parallel):
                    actual = blocks.Reducer()(recycled,length,w)
                for k in ('observed','status','maximum'):
                    self.assertTrue(actual[k].tobytes()==baseline[k].tobytes(),k)
