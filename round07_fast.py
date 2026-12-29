"""Faster Round 7 trace auditing. Executes the original native replay kernel."""
import ctypes as ct
import json
from functools import lru_cache
from pathlib import Path
from collections import Counter
from round07_account import np, DAYS, COLUMNS, digest, schedule
from dependence07 import LO

HOME = Path('market_data/pre_seed_07/fast_v1')
LIB = HOME/'audit.dll'


@lru_cache(None)
def kernel():
    fn = ct.CDLL(str(LIB.resolve())).audit_batch
    fn.argtypes = [ct.c_void_p,ct.c_size_t,ct.c_size_t]+[ct.c_void_p]*13
    fn.restype = ct.c_int
    return fn


def masks(b,causes):
    if set(causes)!=set(np.flatnonzero(b[:,2])):
        raise ValueError('Missing review cause')
    flags = np.zeros((len(b),2),'u4')
    names = {}
    for i,labels in causes.items():
        for j,reopen in enumerate(('entry_after_break','held_across_break')):
            for label in labels:
                name = reopen if label=='reopening' else label
                flags[i,j] |= names.setdefault(name,1<<len(names))
    return flags,names


def replay(cell,rules):
    runner,fixed,causes,st = cell
    engine = runner.engine
    t = runner.tape
    b = t.bars
    n = len(b)
    if (engine.tape is not t or fixed.tape is not t or engine.k!=1 or DAYS!=395
            or engine.limits.capital!=10000 or len(COLUMNS)!=34 or not __debug__):
        raise ValueError('Expected single-cell Round 7 engine')
    limits = np.ascontiguousarray([engine.params,fixed.params],dtype='f8')
    if limits.shape!=(2,9) or limits[:,7].tolist()!=[0,2]:
        raise ValueError('Incorrect modes')
    flags,names = masks(b,causes)
    days = np.searchsorted((b[:,16].astype('i8')-1-LO)//86400,
                           np.arange(DAYS),side='right').astype('i8')
    params = (t.events,b,t.terms,t.forecasts,limits,days,flags)
    if any(not a.flags.c_contiguous or not a.flags.aligned for a in params):
        raise ValueError('Unaligned tape')
    counts,signatures,inverse = [],[],[]
    unique = {}
    for rule in rules:
        valid,sig = schedule(rule,st,runner.eligible,t.regimes,runner.values)
        if sig.shape!=(n,) or sig.dtype!=np.int8:
            raise ValueError('Invalid signal')
        raw = sig.tobytes()
        inverse.append(unique.setdefault(raw,len(unique)))
        counts.append(valid.sum())
        signatures.append(digest(valid.tobytes()+raw))
    # Share computation only for byte-identical signed schedules on this tape.
    signals = np.frombuffer(b''.join(unique),dtype='i1').reshape(-1,n)
    size = 2*len(unique)
    metrics = np.empty((size,34))
    daily = np.empty((size,DAYS))
    decisions = np.empty((size,10),'i8')
    capacity = min(len(unique),64,max(1,(1<<20)//n))
    fills = np.empty((capacity*2,n,6))
    issues = np.empty((capacity*2,n),'u4')
    paths,labels = [],[]

    @lru_cache(None)
    def decode(mask):
        return '+'.join(sorted(k for k,bit in names.items() if mask&bit))

    for first in range(0,len(unique),capacity):
        batch = signals[first:first+capacity]
        j = 2*first
        buffers = (*params,batch,metrics[j:],daily[j:],decisions[j:],fills,issues)
        if kernel()(engine.fn,n,len(batch),*(a.ctypes.data for a in buffers)):
            raise ValueError('Failed native trace validation')
        for k in range(2*len(batch)):
            trades = int(metrics[j+k,3])
            count = int(metrics[j+k,16])
            paths.append(digest(memoryview(fills[k,:trades])))
            checks = Counter(map(decode,issues[k,:count].tolist()))
            labels.append(json.dumps(checks,sort_keys=True))
    def restore(x):
        return x.reshape(len(unique),2,*x.shape[1:])[inverse]
    return dict(valid=np.array(counts),schedule=np.array(signatures),
                daily=restore(daily),metrics=restore(metrics),
                paths=restore(np.array(paths)),flags=restore(np.array(labels)),
                decisions=restore(decisions))
