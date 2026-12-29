"""Reconstruct the disputed days from spot transactions. Never fill inactive time."""
from gap_sources07 import OUT,DAYS,checked,sha,table,np
from prepare07 import BASE,pd
from five_year_fetch import archive
from pathlib import Path

def daily(s,day):
    path=OUT/f'{s}-aggTrades-{day}.zip'
    assert sha(path)==Path(str(path)+'.CHECKSUM').read_text().split()[0]
    a=pd.read_csv(path,header=None,usecols=range(6))
    a.columns=['id','px','qty','first','last','ms']
    start=pd.Timestamp(day,tz='UTC').value//60000000000
    assert a.ms.between(start*60000,(start+1440)*60000-1).all()
    assert a.ms.is_monotonic_increasing and a.id.diff().iloc[1:].eq(1).all()
    assert (a['first'].values[1:]==a['last'].values[:-1]+1).all()
    assert (a.px>0).all() and (a.qty>0).all() and (a['last']>=a['first']).all()
    a['count']=a['last']-a['first']+1
    a['turnover']=a.px*a.qty
    g=a.groupby(a.ms//900000*15).agg(o=('px','first'),h=('px','max'),l=('px','min'),c=('px','last'),
        volume=('qty','sum'),turnover=('turnover','sum'),trades=('count','sum'),begin=('ms','min'),finish=('ms','max'))
    ref=BASE.parent/'repair'/f'{s}-15m-{day[:7]}.zip'
    assert sha(ref)==Path(str(ref)+'.CHECKSUM').read_text().split()[0]
    b=pd.read_csv(ref,header=None)
    b.index=b[0]//60000
    # Compare every traded candle, including the two with truncated end fields.
    q=b.reindex(g.index)
    same=np.isclose(q[[1,2,3,4,5,8]],g[['o','h','l','c','volume','trades']],atol=1e-7,rtol=0).all(axis=1)
    minute=archive(s,day[:7])[0]
    assert sha(minute)==Path(str(minute)+'.CHECKSUM').read_text().split()[0]
    m=pd.read_csv(minute,header=None)
    m=m[(m[0]//60000).between(start,start+1439)]
    counts=m.groupby(m[0]//900000*15)[8].sum()
    mismatch=set(g.index[~same])
    print('differences',sorted(mismatch),flush=True)
    rows=[]
    for t in range(start,start+1440,15):
        status='missing' if t not in b.index else 'truncated' if b.loc[t,6]!=t*60000+899999 else 'checked'
        data=g.loc[t].to_dict() if t in g.index else {}
        rows.append(dict(symbol=s,day=day,t=t,status=status,active=int(bool(data)),
            candle_disagrees=int(t in mismatch or (not data and t in b.index and b.loc[t,8]>0)),
            minute_count=int(counts.get(t,0)),
            **{k:data.get(k,'') for k in g.columns}))
    j=int(a.ms.diff().idxmax())
    return rows,dict(symbol=s,day=day,first_id=int(a['first'].iloc[0]),last_id=int(a['last'].iloc[-1]),
        trades=int(a['count'].sum()),before_ms=int(a.ms.iloc[j-1]),after_ms=int(a.ms.iloc[j]),sha256=sha(path))

def main():
    allrows=[]
    checks=[]
    for s in ['BTCUSDT','ETHUSDT']:
        for day in DAYS:
            rows,check=daily(s,day)
            checks.append(check)
            allrows.extend(rows)
            print(s,day,check['trades'],flush=True)
    table(OUT/'spot_days.csv',checks)
    table(OUT/'spot_15m.csv',allrows)
    print(pd.DataFrame(allrows).groupby(['symbol','status','active']).size())
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
