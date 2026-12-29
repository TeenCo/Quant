import itertools,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from test_sequential_screen import fixture
from sequential_screen import Rule,Venue,ExitPolicy,Series,Limits,context,replay
from screen_tape import compile_tape,Tape,ROOT,screening_venue
from batch_replay import Engine,COLUMNS,verify
from schedule_bank import ScheduleBank,combinations_at,archive,recover,fused_scores,FUSED_DLL


class NativeTests(unittest.TestCase):
    @unittest.skipUnless(FUSED_DLL.exists(),'build the fused Rust library first')
    def test_long_only_cap_and_masks(self):
        symbol='BTCUSDT'
        rng=np.random.default_rng(152)
        # A partial final word, overlapping positions across word boundaries,
        # both rejection directions and a loss large enough to force replays.
        tape=compile_tape({symbol:fixture(symbol,193)},
                          [Rule(symbol,'momentum',Venue(0,.0001,long_only=True))])
        rows=rng.integers(-1,2,(21,193),dtype=np.int8)
        rows[0]=1
        rows[1]=-1
        bank=ScheduleBank(rows)
        tape.terms[0,10]=10.
        for long_only,minimum,cap,stop in [(1,0.,10.,.1),(1,0.,10.,1e-10),
                                           (1,1e9,10.,.1),(0,1e9,10.,.1),(1,0.,1e6,.1)]:
            tape.terms[0,[9,6,10]]=[long_only,minimum,cap]
            e=Engine(tape,Limits(drawdown=stop))
            expected=e.execute(rows)
            actual=fused_scores(e,bank,0,len(rows))
            np.testing.assert_array_equal(expected.view(np.uint64),actual.view(np.uint64))
            if minimum==0:
                self.assertGreater(actual[0,COLUMNS.index('trades')],0)
            if stop<1e-5:
                self.assertTrue(actual[:,COLUMNS.index('halted')].any())

    @unittest.skipUnless(FUSED_DLL.exists(),'build the fused Rust library first')
    def test_fused_output_bytes(self):
        rng=np.random.default_rng(692)
        sym='BTCUSDT'
        for bars,venue in [(4,Venue(0,.001)),(1,Venue(0,0,long_only=True)),
                           (4,Venue(1e9,.01)),(5,Venue(0,.001))]:
            tape=compile_tape({sym:fixture(sym,180)},[Rule(sym,'momentum',venue,ExitPolicy(bars=bars))])
            rows=rng.integers(-1,2,(19,len(tape.bars)),dtype=np.int8)
            for mode,limit in [('neural',.1),('frequency',.1),('capped',1e-6),('fixed',.1)]:
                for votes,workers in [(1,1),(3,2),(5,3)]:
                    bank=ScheduleBank(rows,votes)
                    engine=Engine(tape,Limits(drawdown=limit),mode,workers)
                    start=bank.count-13
                    expected=engine.execute(bank.actions(start,13))
                    actual=fused_scores(engine,bank,start,13)
                    np.testing.assert_array_equal(expected.view(np.uint64),actual.view(np.uint64))

    def test_quorum_ids(self):
        for width,k in [(6,3),(10,5),(11,1)]:
            direct=np.array(list(itertools.combinations(range(width),k)))
            rows=np.random.default_rng(42).integers(-1,2,(width,70),dtype=np.int8)
            bank=ScheduleBank(rows,k)
            for start in (0,1,len(direct)-3):
                np.testing.assert_array_equal(combinations_at(start,3,width,k),direct[start:start+3])
                votes=rows[direct[start:start+3]].sum(1)
                np.testing.assert_array_equal(bank.actions(start,3),np.sign(votes)*(abs(votes)>k//2))

    def test_archive(self):
        tape=compile_tape({'BTCUSDT':fixture()},[Rule('BTCUSDT','momentum',screening_venue('BTCUSDT'))])
        bank=ScheduleBank(np.random.default_rng(11).integers(-1,2,(11,len(tape.bars)),dtype=np.int8),3)
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)/'t'
            tape.save(t)
            p=Path(tmp)/'p'
            archive(t,bank,p,8,26,chunk=10)
            archive(t,bank,p,8,26,chunk=10)
            for i in [8,17,18,33]:
                out,_=recover(t,p,i)
                np.testing.assert_array_equal(list(out.values()),Engine(tape).execute(bank.actions(i,1))[0])
            with self.assertRaises(ValueError):
                archive(t,bank,p,8,26,mode='fixed')
            (p/'bank.i8').write_bytes(b'corrupt')
            with self.assertRaises(ValueError):recover(t,p,8)
            (t/'terms.npy').write_bytes(b'bad')
            with self.assertRaises(ValueError):Tape.load(t)

    def test_stress(self):
        from dataclasses import replace
        syms=('BTCUSDT','AAPL','EURUSD','ETHUSDT')
        rng=np.random.default_rng(991)
        data={}
        for sym in syms:
            bars=[]
            for j,b in enumerate(fixture(sym,130).bars):
                o=100+rng.normal()
                c=o+rng.normal()
                if sym=='EURUSD' and j%5==1:continue
                bars.append(replace(b,o=o,h=max(c,o)+.2,l=min(c,o)-.2,c=c,
                                    complete=j!=82,available=j!=42))
            data[sym]=Series(sym,'15m',bars)
        rules=[Rule(s,'momentum',Venue(0,.001),ExitPolicy(.9,1.3,.7,5)) for s in syms]
        tape=compile_tape(data,rules)
        for mode,stop in [('neural',.1),('frequency',.1),('fixed',.1),('capped',1e-6)]:
            limits=Limits(gross=.12,cluster=.075,single=.07,drawdown=stop,correlation=.1)
            engine=Engine(tape,limits,mode)
            a=rng.integers(-1,2,(4,len(tape.bars)),dtype=np.int8)
            scores=engine.execute(a)
            if FUSED_DLL.exists():
                np.testing.assert_array_equal(scores,fused_scores(engine,ScheduleBank(a),0,len(a)))
            for r,signals in enumerate(a):
                by={(tape.meta['symbols'][int(row[15])],int(row[17])):int(signals[j]) for j,row in enumerate(tape.bars)}
                def override(s,i,*args):
                    ctx=context(s,i,*args)
                    if ctx:ctx['signals']['momentum']=by[s.symbol,i]
                    return ctx
                with patch('sequential_screen.context',override):
                    ref=replay(data,rules,limits=limits,mode=mode)
                native,trace=engine.execute(signals,True)
                np.testing.assert_allclose(scores[r],list(native.values()),rtol=0,atol=0)
                for k in ('net','sharpe','drawdown','trades','pf','rr','fees','tick_cost','halted','peak_entry_risk','peak_entry_gross','cash','scored'):
                    expected=ref['summary'][k]
                    np.testing.assert_allclose(native[k],np.nan if expected is None else expected,atol=1e-10,rtol=1e-10,err_msg=k)
                np.testing.assert_array_equal(trace[trace[:,1]>0,1], [t['units'] for t in sorted(ref['trades'],key=lambda t:(t['start'],t['symbol']))])
                idx=tape.events[tape.events[:,3]>=0,0].astype(int)
                np.testing.assert_allclose(trace[idx,6],np.array(ref['equity'])[:,1],atol=1e-10,rtol=0)
                if stop<.001:self.assertTrue(native['halted'])

    def test_mtf(self):
        data={'BTCUSDT':fixture(),'ETHUSDT':fixture('ETHUSDT')}
        rules=[Rule('BTCUSDT','momentum',Venue(0,0),higher='1h',peer='ETHUSDT')]
        higher={'BTCUSDT':fixture(frame='1h',step=3600)}
        t=compile_tape(data,rules,higher)
        verify(t,replay(data,rules,higher),t.actions({'BTCUSDT':('momentum','any')}))
        with self.assertRaises(ValueError):Engine(t).execute(np.ones((1,len(t.bars)),dtype=float))

class BatchJobTests(unittest.TestCase):
    def test_partition_coverage(self):
        from batch_job import run,partition,audit_parts
        sym='BTCUSDT'
        tape=compile_tape({sym:fixture()},[Rule(sym,'momentum',screening_venue(sym))])
        tape.meta.update(limits=vars(Limits()),mode='neural')
        req=dict(choices=[{sym:['momentum','any']} for _ in range(7)],votes=3,start=3,count=17)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            t=root/'t'
            tape.save(t)
            run(t,req,root/'whole')
            files=[]
            for i in range(4):
                part=partition(req,4,i)
                path=root/f'part_{i:06d}'
                run(t,part,path)
                files.append(next(path.glob('*.f32')))
            self.assertEqual(audit_parts(t,req,root,4),17)
            self.assertEqual(b''.join(p.read_bytes() for p in files),next((root/'whole').glob('*.f32')).read_bytes())
            files[1].write_bytes(b'bad')
            with self.assertRaises(ValueError):audit_parts(t,req,root,4)
            for parts,index in [(2,-1),(2,2),(18,0),(0,0)]:
                with self.assertRaises(ValueError):partition(req,parts,index)

    def test_driver_roundtrip(self):
        from batch_job import prepare,run
        from expand_replay import expand
        from sequential_screen import run as reference
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            plan=dict(frame='1h',start='2021-08-01',until='2021-08-15',
                      rules=[dict(symbol='BTCUSDT',family='momentum',higher='4h'),
                             dict(symbol='ETHUSDT',family='spread',peer='BTCUSDT')])
            request=dict(choices=[{'BTCUSDT':['momentum','any'],'ETHUSDT':['spread','any']}],count=1,compact=True)
            prepare(plan,root/'input')
            run(root/'input',request,root/'job')
            out=expand(root/'input',root/'job',0,root/'candidate')
            ref=reference(plan,root/'reference')
            self.assertEqual(out['trades'],ref['trades'])
            self.assertEqual(out['net'],ref['net'])
            self.assertEqual(out['drawdown'],ref['drawdown'])
            for key in ['brier','ev_abs_error','adverse_brier']:
                self.assertAlmostEqual(out[key],ref['scores']['neural'][key])
            with self.assertRaises(ValueError):
                run(root/'input',dict(request,count=2),root/'job')
            with self.assertRaises(ValueError):
                run(root/'input',dict(request,choices=[{'ETHUSDT':['relative','any']}]),root/'job')

    def test_future_prefix(self):
        from dataclasses import replace
        data=fixture(n=75)
        mutated=Series(data.symbol,data.frame,[replace(b,c=b.l) if i>=54 else b for i,b in enumerate(data.bars)])
        rules=[Rule(data.symbol,'momentum',Venue(0,0))]
        a,b=[compile_tape({s.symbol:s},rules) for s in (data,mutated)]
        np.testing.assert_array_equal(a.forecasts[:55],b.forecasts[:55])
        np.testing.assert_array_equal(a.signals[:55],b.signals[:55])

class ResumeTests(unittest.TestCase):
    def test_interrupted_shard(self):
        from schedule_bank import hashfile
        tape=compile_tape({'BTCUSDT':fixture()},[Rule('BTCUSDT','momentum',screening_venue('BTCUSDT'))])
        matrix=np.random.default_rng(692).integers(-1,2,(10,120),dtype=np.int8)
        bank=ScheduleBank(matrix)
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)/'t'
            tape.save(t)
            p=Path(tmp)/'job'
            import schedule_bank
            owner,method=(schedule_bank,'fused_scores') if FUSED_DLL.exists() else (bank,'actions')
            original=getattr(owner,method)
            def interrupted(*args):
                start,count=args[-2:]
                if start==4:raise InterruptedError
                return original(*args)
            with patch.object(owner,method,interrupted),self.assertRaises(InterruptedError):
                archive(t,bank,p,0,10,chunk=4,compact=True)
            saved=hashfile(p/'0000000000000000.f32')
            self.assertTrue((p/'0000000000000004.partial').exists())
            archive(t,bank,p,0,10,chunk=4,compact=True)
            self.assertEqual(hashfile(p/'0000000000000000.f32'),saved)
            self.assertFalse((p/'0000000000000004.partial').exists())
            recover(t,p,9)
