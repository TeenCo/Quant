"""Synthetic parity, error paths, and recovery for the optional Rust auditor."""
import unittest
from test_round07_driver import toy
from round07_generator import catalogue
from round07_fast import replay, np
from round07_speed import accelerated
import round07_account as account
import round07_family as family


class FastAudit(unittest.TestCase):
    def test_duplicates_and_flags(self):
        cell = toy('b')
        runner,_,causes,st = cell
        runner.tape.bars[74,2] = 1
        causes[74] = ['reopening','quiet_quotes']
        runner.values = np.arange(len(st),dtype=float)[:,None]
        runner.values[::17] = np.nan
        rules = list(catalogue())
        sample = rules[:6]+rules[4096:4102]+rules[:2]
        baseline = account.replay(cell,sample)
        fast = replay(cell,sample)
        for k in baseline:
            self.assertEqual(fast[k].dtype,baseline[k].dtype)
            self.assertEqual(fast[k].tobytes(),baseline[k].tobytes(),k)

    def test_missing_cause(self):
        cell = toy('b')
        cell[2].clear()
        with self.assertRaises(ValueError):
            replay(cell,list(catalogue())[:1])

    def test_shared_weights_and_restore(self):
        x = np.random.default_rng(763).normal(size=(73,395))
        data = dict(x=x,status=np.zeros(73,'u1'),source='test')
        original = account.replay,family.statistics
        for length in family.LENGTHS:
            w = family.weights(family.starts(length),length)
            reference = family.reduce_part(data,length,w)
            with accelerated():
                self.assertIs(account.replay,replay)
                fast = family.reduce_part(data,length,w)
            self.assertEqual(original,(account.replay,family.statistics))
            for k in ('observed','status','maximum'):
                self.assertEqual(reference[k].tobytes(),fast[k].tobytes())

    def test_exception_restores_driver(self):
        original = account.replay,family.statistics
        with self.assertRaises(RuntimeError):
            with accelerated():
                raise RuntimeError('interrupted')
        self.assertEqual(original,(account.replay,family.statistics))
