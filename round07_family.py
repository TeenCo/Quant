"""Two-pass, synchronized single-step maxT with complete-family publication."""
import io
import json
from register_inference07 import LENGTHS, B, starts, weights, adjusted, statistics, np, DAYS
from batch_replay import COLUMNS
from round07_guard import digest

STATUS = ('eligible','unsupported','cash','sparse','unavailable','degenerate')


def pack(**fields):
    stream = io.BytesIO()
    np.savez(stream,**fields)
    return stream.getvalue()


def unpack(data):
    with np.load(io.BytesIO(data),allow_pickle=False) as f:
        return {k:f[k] for k in f.files}


def ids(part):
    return np.arange(part['trial_start'],part['trial_stop'])


def check_plan(parts,n):
    next_id = 0
    for j,p in enumerate(parts):
        if (p['shard']!=j or p['trial_start']!=next_id or not 1<=len(ids(p))<=256
                or p['contrasts']!=3*len(ids(p))):
            raise ValueError('Gap or overlap')
        next_id = p['trial_stop']
    if not n or next_id!=n:
        raise ValueError('Incomplete plan')


def panel(store,p):
    source = store.read(f"replay_{p['shard']}")
    ref = store.read('passive_'+p['cell'])
    data,base = unpack(source),unpack(ref)
    n = len(ids(p))
    np.testing.assert_array_equal(data['trial'],ids(p))
    if (data['cell'].item()!=p['cell'] or data['columns'].tolist()!=COLUMNS or
            data['modes'].tolist()!=['neural','fixed'] or len(set(data['rule']))!=n or
            data['valid'].shape!=(n,) or data['schedule'].shape!=(n,) or
            data['paths'].shape!=(n,2) or data['flags'].shape!=(n,2) or
            data['decisions'].shape!=(n,2,10)):
        raise ValueError('Incomplete replay ledger')
    y,m = data['daily'],data['metrics']
    if y.shape!=(n,2,DAYS) or m.shape!=(n,2,len(COLUMNS)) or not np.isfinite(y).all():
        raise ValueError('Incomplete panel')
    if m[:,:,COLUMNS.index('exit_size_failures')].any():
        raise ValueError('Invalid exit')
    net = np.prod(1+y,axis=2)-1
    np.testing.assert_allclose(net,m[:,:,0],rtol=0,atol=1e-10)
    meta = json.loads(base['metadata'].item())
    hold = base['daily']
    if hold.shape!=(DAYS,) or not np.isfinite(hold).all():
        raise ValueError('Invalid reference')
    available = meta['status']=='available'
    if available:
        np.testing.assert_allclose(np.prod(1+hold)-1,meta['net'],atol=1e-10,rtol=0)
    x = np.stack((y[:,0],y[:,0]-hold,y[:,0]-y[:,1]),axis=1).reshape(-1,DAYS)
    gains = np.column_stack((net[:,0],net[:,0]-meta.get('net',0),net[:,0]-net[:,1]))
    status = np.zeros((n,3),dtype='u1')
    strategy = y[:,0]
    count = m[:,0,COLUMNS.index('trades')]
    status[(count<30)|((strategy!=0).sum(1)<30)|(strategy.std(1)==0)] = 3
    status[count==0] = 2
    status[data['valid']==0] = 1
    if not available:
        status[:,1] = 4
        gains[:,1] = np.nan
    status[(np.ptp(x,axis=1)==0).reshape(n,3)&(status==0)] = 5
    veto = (m[:,:,COLUMNS.index('suspect_trades')]>0).any(1)
    if meta.get('flags') or 'EURUSD' in p['cell']:
        veto[:] = True
    return dict(x=x,status=status.ravel(),veto=veto,gains=gains,metrics=m,
                source=digest((digest(source)+digest(ref)).encode()))


def reduce_part(a,length,w):
    status = a['status'].copy()
    obs = np.full(len(status),np.nan)
    maxima = np.full(B,-np.inf)
    indices = np.flatnonzero(status==0)
    for i in range(0,len(indices),64):
        group = indices[i:i+64]
        try:
            values,null = statistics(a['x'][group],length,w)
        except ValueError as err:
            if str(err)!='Invalid scale':
                raise
            for k in group:
                try:
                    v,z = statistics(a['x'][[k]],length,w)
                except ValueError as e:
                    if str(e)!='Invalid scale':
                        raise
                    status[k] = 5
                    continue
                obs[k] = v[0]
                np.maximum(maxima,z[0],out=maxima)
            continue
        obs[group] = values
        np.maximum(maxima,null.max(0),out=maxima)
    return dict(observed=obs,maximum=maxima,status=status,source=a['source'])


def family(store,parts,n):
    check_plan(parts,n)
    # First reconcile the entire replay set, including passive references.
    fingerprints = []
    veto = np.empty(n,bool)
    gains = np.empty((n,3))
    fields = ['net','sharpe','drawdown','trades','pf','cash','fees','tick_cost','suspect_trades']
    summaries = np.empty((n,2,len(fields)))
    for p in parts:
        a = panel(store,p)
        fingerprints.append(a['source'])
        veto[ids(p)],gains[ids(p)] = a['veto'],a['gains']
        summaries[ids(p)] = a['metrics'][:,:,[COLUMNS.index(k) for k in fields]]
    for length in LENGTHS:
        w = weights(starts(length),length)
        for p,fp in zip(parts,fingerprints,strict=True):
            name = f"null_{length}_{p['shard']}"
            if store.read(name,False) is None:
                a = panel(store,p)
                if a['source']!=fp:
                    raise ValueError('Replay changed')
                store.commit(name,pack(**reduce_part(a,length,w),trial=ids(p),length=length))
        del w

    # All lengths and shards must be verified before producing any adjusted p.
    obs = np.full((3,n*3),np.nan)
    status = np.empty((3,n*3),dtype='u1')
    maxima = np.full((3,B),-np.inf)
    for i,length in enumerate(LENGTHS):
        for p,fp in zip(parts,fingerprints,strict=True):
            result = unpack(store.read(f"null_{length}_{p['shard']}"))
            np.testing.assert_array_equal(result['trial'],ids(p))
            s,v,z = result['status'],result['observed'],result['maximum']
            if (result['source'].item()!=fp or result['length'].item()!=length
                    or s.shape!=(p['contrasts'],) or v.shape!=s.shape or z.shape!=(B,)
                    or (s>=len(STATUS)).any() or not np.array_equal(s==0,np.isfinite(v))
                    or not (np.isfinite(z).all() if (s==0).any() else np.isneginf(z).all())):
                raise ValueError('Unreconciled null shard')
            sl = slice(3*p['trial_start'],3*p['trial_stop'])
            obs[i,sl],status[i,sl] = v,s
            np.maximum(maxima[i],z,out=maxima[i])
    pvalues = np.ones_like(obs)
    for i in range(3):
        valid = status[i]==0
        if valid.any():
            pvalues[i,valid] = adjusted(obs[i,valid],maxima[i])
    favorable = ((pvalues.reshape(3,n,3)<=.05).all(axis=(0,2)) &
                 (gains>0).all(axis=1) & ~veto)
    # Keep undefined ratios missing and provide their denominators.
    medians = np.array([[np.median(col[~np.isnan(col)]) if (~np.isnan(col)).any() else np.nan
                         for col in summaries[:,j].T] for j in range(2)])
    payload = pack(adjusted=pvalues,status=status,status_names=STATUS,observed=obs,
                   metric_names=fields,medians=medians,defined=(~np.isnan(summaries)).sum(0),
                   lengths=LENGTHS,maximum=maxima,gains=gains,veto=veto,
                   favorable=favorable,eligible_counts=(status==0).sum(1),
                   sources=fingerprints)
    previous = store.read('family',False)
    if previous is None:
        store.commit('family',payload)
    elif previous!=payload:
        raise ValueError('Family mismatch')
    return int((status==0).sum())
