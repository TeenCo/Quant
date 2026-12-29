"""Independent calendar replay and population/retained summaries for Seed 5."""
from seed05_features import ROOT,KEYS,SIDE,library,np,json,digest,TICKS,FEE_RATES,features,size
from seed05 import TOTAL,OFF,WIDTHS
import csv,time


def write(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def replay(r,d,b,s,parts):
    sym=r['symbol']
    n=r['n']
    rules=library()
    sign=1-2*s
    masks=[]
    out=[]
    for ids in r['ids']:
        assert all(o<=i<o+w for o,w,i in zip(OFF,WIDTHS,ids))
        ix=rules[ids][d['state']]
        vote=np.take_along_axis(d['votes'],abs(ix)-1,axis=1)==(ix>0)
        m=d['ok']&(vote.sum(1)>=2)
        assert all(np.count_nonzero(m^prev)*100>=12*n for prev in masks)
        masks.append(m)
        entry=b[8:,2][m]+sign*TICKS[sym]
        exit_price=b[8:,5][m]-sign*TICKS[sym]
        cash=d['notional'][m,s]
        units=cash/entry
        fee=units*(entry+exit_price)*FEE_RATES[sym]
        raw=units*sign*(exit_price-entry)-fee
        np.testing.assert_allclose(d['pnl'][m,s]/1e6,raw,atol=5.001e-7,rtol=0)
        usd=np.zeros(n)
        usd[m]=d['pnl'][m,s]/1e6
        block=np.bincount(np.arange(n)*3//n,weights=usd)
        stats=parts[ids].sum(0)
        np.testing.assert_allclose(block,stats[1:4]/1e6,atol=1e-8)
        assert m.sum()==stats[0]>=30 and sum(block>0)>=2 and usd.sum()>usd.max()
        eq=np.r_[10000,10000+usd.cumsum()]
        assert eq.min()>0
        ret=usd/eq[:-1]
        wins=usd[usd>0]
        losses=-usd[usd<0]
        sel=m&(d['hist']>=30)
        p=d['p'][sel,s]
        y=usd[sel]>0
        out.append(dict(symbol=sym,frame=r['frame'],side=SIDE[s],components='-'.join(map(str,ids)),
            net=usd.sum()/10000,sharpe=ret.mean()/ret.std(ddof=1)*np.sqrt(d['annual']),
            dd=max(1-eq/np.maximum.accumulate(eq)),trades=m.sum(),cash=n-m.sum(),
            pf=wins.sum()/losses.sum() if len(losses) else np.nan,
            rr=wins.mean()/losses.mean() if len(losses) else np.nan,
            mean_size=cash.mean(),max_size=cash.max(),fees=fee.sum(),tick_cost=2*TICKS[sym]*units.sum(),
            scored=len(p),mean_p=p.mean() if len(p) else np.nan,brier=((p-y)**2).mean() if len(p) else np.nan,
            base_brier=((d['base'][sel,s]-y)**2).mean() if len(p) else np.nan))
    return out


def audit():
    groups,kept,quality=[],[],[]
    for sym,f in KEYS:
        prefix=f'{sym}_{f}'
        end=ROOT/(prefix+'_short.json')
        for _ in range(600):
            if end.exists():
                break
            time.sleep(1)
        b=np.load(ROOT/(prefix+'.npy'))
        feat=ROOT/(prefix+'.npz')
        with np.load(feat) as data:
            d=dict(data)
        n=len(b)-8
        state,x,risk=features(b)
        np.testing.assert_array_equal(x,d['votes'])
        np.testing.assert_array_equal(state,d['state'])
        np.testing.assert_allclose(d['p'].sum(1),1)
        np.testing.assert_allclose(size(d['p'],risk,d['annual']),d['notional'])
        assert (d['notional']<=2000).all() and (d['notional']*risk[:,None]<=25.000001).all()
        assert np.array_equal(d['hist'],np.r_[0,0,np.cumsum(d['ok'])[:-2]])
        sel=(d['hist']>=30)&d['ok']
        y=d['pnl'][sel]>0
        quality.append(dict(symbol=sym,frame=f,bars=len(b),available=b[:,6].sum(),complete=b[:,7].sum() if f!='1d' else '',
            scored=sel.sum(),brier=np.mean((d['p'][sel,:2]-y)**2),base_brier=np.mean((d['base'][sel,:2]-y)**2),
            min_size=d['notional'][d['ok']].min(),max_size=d['notional'][d['ok']].max()))
        for s,side in enumerate(SIDE):
            name=prefix+'_'+side
            r=json.loads((ROOT/(name+'.json')).read_text())
            assert r.pop('feature_hash')==digest(feat)
            parts=np.fromfile(ROOT/(name+'.parts'),dtype='<i8').reshape(850,7)
            rows=replay(r,d,b,s,parts)
            assert len(rows)==r['kept']
            kept.extend(rows)
            del r['ids']
            for col in ['net','sharpe','dd','trades','cash','pf','rr','mean_size']:
                r['median_'+col]=np.nanmedian([a[col] for a in rows]) if rows else ''
            groups.append(r)
        print(prefix,'verified',flush=True)
    assert sum(r['total'] for r in groups)==100_000_000_000
    frames=[]
    for frame in dict.fromkeys(r['frame'] for r in groups):
        subset=[r for r in groups if r['frame']==frame]
        selected=[a for a in kept if a['frame']==frame]
        def total(k):
            return sum(r[k] for r in subset)
        row=dict(frame=frame,**{k:total(k) for k in ['total','unique','positive','passed','unique_pass','kept']},
                 mean_net=total('mean_net')/8,mean_trades=total('mean_trades')/8,mean_cash=total('mean_cash')/8,
                 pooled_pf=total('gross_win')/total('gross_loss'),
                 pooled_rr=total('gross_win')*total('losses')/(total('gross_loss')*total('wins')))
        for col in ['net','sharpe','dd','trades','cash','pf','rr','mean_size']:
            row['median_'+col]=np.nanmedian([a[col] for a in selected]) if selected else ''
        frames.append(row)
    write('review.csv',kept)
    write('summary.csv',groups)
    write('frames.csv',frames)
    write('quality.csv',quality)
    print({k:sum(r[k] for r in frames) for k in ('total','unique','passed','unique_pass','positive','kept')})
    (ROOT/'checksums.json').write_text(json.dumps({p.name:digest(p) for p in ROOT.iterdir()
        if p.name!='checksums.json' and not p.name.startswith('synthetic')},indent=2))


if __name__=='__main__':
    audit()
