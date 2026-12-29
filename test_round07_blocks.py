"""Byte parity with the dense, registered bootstrap including exceptional cases."""
import unittest
from round07_family import pack
from round07_blocks import Reducer, dense, B, DAYS, LENGTHS, np, starts, weights


class Blocks(unittest.TestCase):
    def compare(self,x,length,status=None):
        data = dict(x=x,status=np.zeros(len(x),'u1') if status is None else status,source='test')
        w = weights(starts(length),length)
        baseline = dense(data,length,w)
        reducer = Reducer()
        actual = reducer(data,length,w)
        self.assertTrue(pack(**actual)==pack(**baseline))
        for k in ('observed','maximum','status'):
            self.assertEqual(actual[k].tobytes(),baseline[k].tobytes(),k)
        return reducer

    def test_registered_lengths_and_odd_tail(self):
        for length in LENGTHS:
            with self.subTest(length=length):
                x = np.random.default_rng(length).normal(size=(139,DAYS))
                status = np.zeros(139,'u1')
                status[3:7] = [1,2,3,4]
                self.assertEqual(self.compare(x,length,status).draws,B)

    def test_ties_across_batches(self):
        x = np.random.default_rng(23).normal(size=(64,DAYS))
        r = self.compare(np.vstack((x,x)),14)
        self.assertEqual(r.uncertain,B)

    def test_near_ties_and_sparse_values(self):
        x = np.zeros((32,DAYS))
        x[:,::11] = np.random.default_rng(71).normal(size=x[:,::11].shape)
        y = x.copy()
        y[:,0] += 1e-14
        r = self.compare(np.vstack((x,y)),7)
        self.assertEqual(r.uncertain,B)

    def test_empty(self):
        self.assertEqual(self.compare(np.zeros((64,DAYS)),28,np.ones(64,'u1')).draws,0)

    def test_wrong_weights(self):
        x = np.random.default_rng(5).normal(size=(64,DAYS))
        w = weights(starts(14),14)
        w[0,0] += 1
        with self.assertRaises(ValueError):
            Reducer()(dict(x=x,status=np.zeros(64,'u1'),source='test'),14,w)
