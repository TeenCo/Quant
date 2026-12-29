"""Only invented bars and toy ledgers. Never enter production mode."""
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import subprocess
import sys
import os
from pathlib import Path
import json
from round07_guard import Guard,Store
from round07_driver import replay_all
from round07_account import passive, audited, Engine, np, COLUMNS
from round07_family import family, panel, unpack, pack, check_plan, LENGTHS, B, starts, weights, reduce_part
from test_sequential_screen import fixture
from screen_tape import compile_tape, Rule, screening_venue
from freeze_round07 import shards
from round07_generator import catalogue

LIMITS = dict(active_seconds=300,max_output_bytes=100<<20,reserve_free_bytes=1<<20)


def toy(key):
    s = 'BTCUSDT'
    t = compile_tape({s:fixture(s,160 if key=='a' else 192,86400,'1d')},[Rule(s,'momentum',screening_venue(s))])
    ready = t.bars[:,0]==0
    runner = SimpleNamespace(tape=t,engine=Engine(t),eligible=ready,values=None)
    causes = {}
    if key=='b':
        t.bars[75,2] = 1
        causes = {75:['shortened']}
    return runner,Engine(t,mode='fixed'),causes,np.where(ready,0,-1)


class Driver(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.guard = Guard(self.root,LIMITS,'test')
        self.addCleanup(self.guard.close)
        self.store = Store(self.guard)
        self.parts = list(shards([('a',0,0),('b',0,0)],2))
        self.rules = list(catalogue())[:2]

    def test_native_fills(self):
        runner,fixed,causes,_ = toy('a')
        b = runner.tape.bars
        y,m = passive(runner.tape,causes)
        q = m['quantity']
        self.assertLessEqual(q*m['entry']*1.001,2000)
        self.assertAlmostEqual(m['entry'],b[14,7]+.01)
        self.assertAlmostEqual(m['exit'],b[-1,6]-.01)
        self.assertAlmostEqual(np.prod(1+y)-1,m['net'])
        self.assertAlmostEqual(m['fees'],q*(m['entry']+m['exit'])*.001)
        self.assertAlmostEqual(m['tick_cost'],.02*q)
        for engine in (runner.engine,fixed):
            y,metrics,_,_,_ = audited(engine,np.ones(len(b),dtype='i1'),{})
            self.assertGreater(metrics[3],30)
            self.assertAlmostEqual(metrics[0],np.prod(1+y)-1)
        b[-1,13] = -100000.
        with self.assertRaises(ValueError):
            passive(runner.tape,causes)

    def test_recovery_and_family(self):
        original = self.store.commit
        def interrupted(name,data):
            if name=='replay_1':
                self.guard.write(self.root/name,data[:100])
                raise InterruptedError
            original(name,data)
        with patch.object(self.store,'commit',interrupted),self.assertRaises(InterruptedError):
            replay_all(self.store,self.parts,self.rules,toy)
        first = self.store.read('replay_0')
        with self.assertRaises(ValueError):
            family(self.store,self.parts,4)
        self.assertFalse((self.root/'family.ok').exists())
        def resume(key):
            self.assertEqual(key,'b')
            return toy(key)
        replay_all(self.store,self.parts,self.rules,resume)
        self.assertEqual(first,self.store.read('replay_0'))
        def stop_null(name,data):
            if name=='null_7_1':
                raise InterruptedError
            original(name,data)
        with patch.object(self.store,'commit',stop_null),self.assertRaises(InterruptedError):
            family(self.store,self.parts,4)
        self.assertIsNone(self.store.read('family',False))
        self.assertGreater(family(self.store,self.parts,4),0)
        saved = self.store.read('family')
        family(self.store,self.parts,4)
        self.assertEqual(saved,self.store.read('family'))
        result = unpack(saved)
        self.assertTrue(result['veto'][2:].all())
        self.assertFalse(result['favorable'][2:].any())
        self.assertTrue((result['adjusted'][result['status']!=0]==1).all())
        panels = [panel(self.store,p) for p in self.parts]
        x = np.vstack([a['x'] for a in panels])
        for h,length in enumerate(LENGTHS):
            use = result['status'][h]==0
            matrix = x[use]
            centered = matrix-matrix.mean(1,keepdims=True)
            draws = weights(starts(length),length)
            q,r = divmod(395,length)
            def var(k):
                sums = np.lib.stride_tricks.sliding_window_view(
                    np.hstack((centered,centered[:,:k-1])),k,axis=1).sum(2)
                return sums.var(1)
            scale = np.sqrt(q*var(length)+var(r))
            null = ((centered@draws.T)/scale[:,None]).max(0)
            np.testing.assert_allclose(null,result['maximum'][h],atol=1e-10)
            obs = matrix.sum(1)/scale
            expected = (1+(null[None,:]>=obs[:,None]).sum(1))/(B+1)
            np.testing.assert_array_equal(expected,result['adjusted'][h,use])
        (self.root/'null_7_0').write_bytes(b'damaged')
        with self.assertRaises(ValueError):
            family(self.store,self.parts,4)

    def test_empty(self):
        rules = [dict(r,word=0) for r in self.rules]
        replay_all(self.store,self.parts,rules,toy)
        self.assertEqual(family(self.store,self.parts,4),0)
        result = unpack(self.store.read('family'))
        self.assertTrue((result['adjusted']==1).all())
        self.assertFalse(result['favorable'].any())

    def test_multiple_batches(self):
        x = np.random.default_rng(2027).normal(size=(132,395))
        flags = np.zeros(132,dtype='u1')
        flags[2:5] = [1,3,4]
        w = weights(starts(14),14)
        a = dict(x=x,status=flags,source='synthetic')
        result = reduce_part(a,14,w)
        from register_inference07 import statistics
        expected,draws = statistics(x[flags==0],14,w)
        np.testing.assert_allclose(result['maximum'],draws.max(0),atol=1e-12)
        np.testing.assert_allclose(result['observed'][flags==0],expected)
        self.assertTrue(np.isnan(result['observed'][flags!=0]).all())

    def test_limits(self):
        with self.assertRaises(OSError):
            self.guard.check(110<<20)
        with patch('round07_guard.shutil.disk_usage',return_value=SimpleNamespace(free=0)):
            with self.assertRaises(OSError):
                self.guard.check()
        with self.assertRaises(OSError):
            Guard(self.root,LIMITS,'test')
        with self.assertRaises(ValueError):
            check_plan(self.parts[:-1],4)
        with self.assertRaises(ValueError):
            check_plan(self.parts[::-1],4)

    def test_reservation(self):
        path = self.root/'retry'
        g = Guard(path,LIMITS,'retry')
        g.stop.set()
        g.monitor.join()
        g.lock.close()  # simulate crash without a refund
        resumed = Guard(path,LIMITS,'retry')
        self.assertGreaterEqual(resumed.base,60)
        resumed.close()
        with self.assertRaises(ValueError):
            Guard(path,LIMITS,'different')

    def test_watchdog(self):
        code = ("from round07_guard import Guard;import time,sys;"
                "g=Guard(sys.argv[1],dict(active_seconds=.5,max_output_bytes=1000000,"
                "reserve_free_bytes=0),'timeout');time.sleep(5)")
        proc = subprocess.run([sys.executable,'-c',code,str(self.root/'timed')],timeout=15)
        self.assertEqual(proc.returncode,75)
        self.assertEqual(json.loads((self.root/'timed'/'clock.json').read_text())['charged'],.5)

    def test_memory_limit(self):
        code = ("from round07_guard import memory_job;h=memory_job(128<<20)\n"
                "try: x=bytearray(160<<20)\nexcept MemoryError: exit(0)\nexit(1)")
        subprocess.run([sys.executable,'-c',code],check=True,timeout=15)
