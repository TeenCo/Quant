"""Native batch executor for fixed, externally specified signal schedules."""
import ctypes as ct
from dataclasses import astuple
from pathlib import Path
import json
import numpy as np
from screen_tape import Tape,ROOT,Limits,KEYS,vector,digest

DLL=ROOT/'replay.dll'
COLUMNS=('net sharpe drawdown trades pf rr fees tick_cost cash occupied drawdown_reject short_unavailable '
         'risk_limit order_minimum peak_entry_gross peak_entry_risk suspect_trades exit_size_failures scored '
         'brier adverse_brier ev_abs_error log_loss interval_hit base_brier base_adverse_brier base_ev_abs_error '
         'base_log_loss base_interval_hit halted wins losses gross_win gross_loss').split()
REASONS=['','risk_exit','gap_stop','gap_target','stop','trailing','target','time','end']
DECISIONS=['entered','no_open','history_quality','no_signal','drawdown','short_unavailable',
           'risk_limit','order_minimum','','occupied']


class Engine:
    def __init__(self,tape,limits=Limits(),mode='neural',workers=2):
        self.tape=tape
        self.n=n=len(tape.bars)
        self.k=k=len(tape.terms)
        self.workers=workers
        self.mode=mode
        self.limits=limits
        if not 1<=workers<=16 or not n or not 1<=k<=4:
            raise ValueError('Invalid tape or thread count')
        for x,shape in [(tape.events,(2*n,10)),(tape.bars,(n,18)),(tape.terms,(k,11)),
                        (tape.forecasts,(n,2,2,43))]:
            if (x.shape!=shape or x.dtype!=np.float64 or not x.flags.c_contiguous
                    or not x.flags.aligned or not np.isfinite(x).all()):
                raise ValueError('Invalid native input')
        self.params=np.array([limits.capital,limits.single,limits.gross,limits.cluster,limits.risk,
            limits.book_risk,limits.correlation,('neural','frequency','fixed','capped').index(mode),
            limits.drawdown],dtype=np.float64)
        self.fn=ct.CDLL(str(DLL.resolve())).replay_batch
        self.fn.argtypes=[ct.c_size_t]*4+[ct.c_void_p]*8
        self.fn.restype=ct.c_int

    def execute(self,actions,trace=False):
        a=np.asarray(actions)
        if a.ndim==1:a=a[None,:]
        if (a.ndim!=2 or a.shape[1]!=self.n or not len(a) or a.dtype!=np.int8
                or a.min() < -1 or a.max()>1 or (trace and len(a)!=1)):
            raise ValueError('Expected int8 schedules (batch,bars), short=-1, flat=0, long=1')
        a=np.ascontiguousarray(a)
        result=np.empty((len(a),len(COLUMNS)))
        log=np.zeros((self.n,8)) if trace else None
        t=self.tape
        args=(t.events,t.bars,t.terms,t.forecasts,self.params,a,result)
        if self.fn(self.n,len(a),self.k,self.workers,*(x.ctypes.data for x in args),
                   log.ctypes.data if trace else None):
            raise ValueError('Invalid native replay')
        return (dict(zip(COLUMNS,result[0])),log) if trace else result

    def stream(self,batches,output):
        """Keep all 34 doubles in input order. No sorting, eligibility gates or selection."""
        output=Path(output)
        output.mkdir(parents=True,exist_ok=False)
        plan=dict(columns=COLUMNS,limits=astuple(self.limits),mode=self.mode,tape=self.tape.meta,
                  library=digest(DLL.read_bytes()))
        (output/'plan.json').write_text(json.dumps(plan,indent=2))
        count=0
        with (output/'results.f64').open('xb') as f,(output/'index.jsonl').open('x') as ledger:
            for batch in batches:
                scores=self.execute(batch)
                scores.tofile(f)
                ledger.write(json.dumps(dict(first=count,count=len(scores),
                    input_sha256=digest(np.asarray(batch).tobytes()),output_sha256=digest(scores.tobytes())))+'\n')
                count+=len(scores)
        (output/'completed.json').write_text(json.dumps(dict(rows=count)))
        return count


def verify(tape,result,actions):
    out,tr=Engine(tape).execute(actions,True)
    stats=result['summary']
    fields='net sharpe drawdown trades pf rr fees tick_cost cash peak_entry_gross peak_entry_risk suspect_trades exit_size_failures scored halted'.split()
    for key in fields:
        expected=stats[key] if stats[key] is not None else np.nan
        np.testing.assert_allclose(out[key],expected,atol=1e-10,rtol=1e-10,err_msg=key)
    for model,d in stats['scores'].items():
        for key,v in d.items():
            np.testing.assert_allclose(out[('base_' if model=='frequency' else '')+key],v,atol=1e-10,rtol=1e-10)
    from collections import Counter
    assert Counter(DECISIONS[int(k)] for k in tr[:,0])==stats['decisions']
    ends=tape.events[tape.events[:,3]>=0,0].astype(int)
    np.testing.assert_array_equal(tape.bars[ends,16],np.array(result['equity'])[:,0])
    np.testing.assert_allclose(tr[ends,6],np.array(result['equity'])[:,1],rtol=0,atol=1e-10)
    by_open={(tape.meta['symbols'][int(row[15])],int(row[14])):j for j,row in enumerate(tape.bars)}
    by_end={(tape.meta['symbols'][int(row[15])],int(row[16])):j for j,row in enumerate(tape.bars)}
    for sig in result['signals']:
        j=by_open[sig['symbol'],sig['start']]
        assert DECISIONS[int(tr[j,0])]==sig['status']
        assert actions[j]==sig['side']
        for k,key in enumerate(('neural','frequency')):
            if not np.array_equal(tape.forecasts[j,int(sig['side']==1),k],vector(sig[key])):
                raise AssertionError(('forecast',key,j))
    for trade in result['trades']:
        i=by_open[trade['symbol'],trade['start']]
        j=by_end[trade['symbol'],trade['end']]
        assert tr[j,7]==i and REASONS[int(tr[j,3])]==trade['reason']
        assert tr[i,1]==trade['units'] and tr[i,2]==trade['entry']
        assert tr[j,4]==trade['exit'] and tr[j,5]==trade['pnl']
    np.testing.assert_allclose(Engine(tape).execute(actions)[0],list(out.values()),rtol=0,atol=0)
    print('matched',len(result['signals']),'signals',len(result['trades']),'fills pairs',len(ends),'marks',flush=True)


if __name__=='__main__':
    for name,folder in [('daily','18_BTCUSDT_1d'),('hourly','10_BTCUSDT_1h'),('portfolio','26_portfolio_1h')]:
        t=Tape.load(ROOT/name)
        result={k:json.loads((ROOT.parent/'timing_a'/folder/(k+'.json')).read_text()) for k in ('summary','signals','equity','trades')}
        verify(t,result,t.actions({s:('momentum','any') for s in t.meta['symbols']}))
