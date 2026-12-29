"""One-cell specialization and a bounded in-memory cache of verified contrasts."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
from unittest.mock import patch
import round07_fast as fast
from round07_fast import np
from round07_family import panel as checked_panel

HOME = Path('market_data/pre_seed_07/single_v1')
DLL = HOME/'single.dll'


def compile_library():
    HOME.mkdir(exist_ok=True)
    if DLL.exists():
        raise FileExistsError(DLL)
    src = Path('batch_replay.rs').read_bytes()+b'\n'+Path('round07_single.rs').read_bytes()
    subprocess.run(['rustc','--crate-name','round07_single','--edition=2024',
                    '--crate-type','cdylib','-C','target-cpu=native','-O','-','-o',str(DLL)],
                   input=src,check=True)


@lru_cache(None)
def lib():
    dll = ct.CDLL(str(DLL.resolve()))
    dll.prepare_single.argtypes = [ct.c_size_t]+[ct.c_void_p]*5
    dll.prepare_single.restype = ct.c_int
    return dll


def flat_table(engine):
    # If neither constant direction can make a first entry at initial equity,
    # no sequence can make one. Retain the actual rejection code for each side.
    codes = []
    for side in (-1,0,1):
        m,tr = engine.execute(np.full(engine.n,side,dtype='i1'),True)
        if m['trades']:
            return None
        codes.append(tr[:,0].astype('u1'))
    return np.stack(codes,axis=1),np.array([m[k] for k in fast.COLUMNS])


class Single:
    def __init__(self):
        self.runner = None

    def prepare(self,runner,fixed):
        tape = runner.tape
        n = len(tape.bars)
        if runner.engine.k!=1 or fixed.tape is not tape or runner.engine.tape is not tape:
            raise ValueError('Expected one verified shared tape')
        self.rows = np.empty((n,20),'f8')
        original = fast.kernel()
        args = tape.events,tape.bars,tape.terms,tape.forecasts,self.rows
        if lib().prepare_single(n,*(v.ctypes.data for v in args)):
            raise ValueError('Invalid event layout')

        def dispatch(fn,count,m,events,*buffers):
            if count!=n or events!=tape.events.ctypes.data:
                raise ValueError('Changed event clock')
            return original(lib().single,n,m,self.rows.ctypes.data,*buffers)
        self.dispatch = dispatch
        self.flat = [flat_table(runner.engine),flat_table(fixed)]
        self.runner = runner

    def __call__(self,cell,rules):
        runner,fixed,causes,st = cell
        if self.runner is not runner:
            self.prepare(runner,fixed)
        if any(v is None for v in self.flat):
            with patch.object(fast,'kernel',return_value=self.dispatch):
                return fast.replay(cell,rules)
        fast.masks(runner.tape.bars,causes)
        n = len(rules)
        metrics = np.empty((n,2,34))
        decisions = np.empty((n,2,10),'i8')
        counts,signatures = [],[]
        index = np.arange(len(st))
        for i,rule in enumerate(rules):
            valid,sig = fast.schedule(rule,st,runner.eligible,runner.tape.regimes,runner.values)
            counts.append(valid.sum())
            signatures.append(fast.digest(valid.tobytes()+sig.tobytes()))
            for j,(codes,m) in enumerate(self.flat):
                d = np.bincount(codes[index,sig+1],minlength=10)
                if d[0] or d[9] or d[1:8].sum()!=len(st):
                    raise ValueError('Unexpected trade in flat cell')
                decisions[i,j] = d
                metrics[i,j] = m
                metrics[i,j,10:14] = d[4:8]
        return dict(valid=np.array(counts),schedule=np.array(signatures),
                    daily=np.zeros((n,2,395)),metrics=metrics,
                    paths=np.full((n,2),fast.digest(b'')),flags=np.full((n,2),'{}'),
                    decisions=decisions)


class Panels:
    """Hold only eligible vectors between bootstrap passes under the exclusive lock."""
    def __init__(self,limit=680<<20):
        self.remaining = limit
        self.cache = {}

    def __call__(self,store,p):
        key = p['shard']
        if key not in self.cache:
            data = checked_panel(store,p)
            status = data['status']
            keep = status==0
            size = int(keep.sum())*395*8+status.nbytes
            if size<=self.remaining:
                self.cache[key] = (status.copy(),data['source'],data['x'][keep])
                self.remaining -= size
            return data
        status,source,rows = self.cache[key]
        x = np.empty((len(status),395))
        x[status==0] = rows
        return dict(x=x,status=status,source=source)


if __name__=='__main__':
    compile_library()
