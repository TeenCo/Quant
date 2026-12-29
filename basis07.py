"""Audit only. Never feed an adjusted reference price to the execution tape."""
from gap_equity07 import *
from prepare07 import LO,HI
from reduce07 import dump
DIV={'2020-11-06':.205,'2021-02-05':.205,'2021-05-07':.22,'2021-08-06':.22,'2021-11-05':.22}

def main():
    bars=checked('AAPL','1d')
    df,paths=base('AAPL')
    primary=json.loads((BASE/'AAPL.json').read_text())
    assert all(sha(p)==primary['inputs'][str(p)] for p in paths)
    refs=[Path('market_data/history/minutes/AAPL')/(m+'.parquet') for m in MONTHS]
    alt=duckdb.execute('select * from read_parquet(?) order by t',[list(map(str,refs))]).df()
    assert alt.t.is_unique and set(alt.source)=={'pitrading'}
    ref=alt.set_index('t')
    baseline=df.drop_duplicates('t',keep=False).set_index('t')
    rows=[]
    errors=[]
    disputes=[]
    factor=None
    for b in bars.itertuples():
        day=str(pd.Timestamp(b.start*60,unit='s').date())
        t=np.arange(b.start,b.end)
        c=baseline.c.reindex(t)
        other=ref.close.reindex(t)
        common=c.notna()&other.notna()
        assert len(t[common])>=.9*len(t)
        raw=c[common]/other[common]
        div=DIV.get(day,0.)
        if factor is None:factor=float(raw.median())
        elif div:factor*=1-div/last
        last=b.c
        residual=(raw/factor-1)*10000
        rows.append(dict(day=day,common=int(common.sum()),cash=div,factor=factor,observed=raw.median(),
            raw_bp=(raw.median()-1)*10000,residual_bp=residual.median(),p95_abs_bp=residual.abs().quantile(.95)))
        if len(rows)>1:errors.extend(residual.abs().tolist())
        for k in t[c.isna()]:
            matches=df[df.t==k]
            disputes.append(dict(day=day,t=int(k),rows=len(matches),reference=int(pd.notna(other.loc[k])),
                factor=factor,classification='conflicting_timestamp' if len(matches) else 'missing_primary',
                source_activity='observed_elsewhere' if pd.notna(other.loc[k]) else 'unresolved'))
    assert len(disputes)==101 and len(rows)==272
    table(OUT/'basis.csv',rows)
    table(OUT/'aapl_disputes.csv',disputes)
    d=pd.DataFrame(rows)
    print(d[(d.cash>0)|d.day.isin([r['day'] for r in disputes])].to_string(index=False))
    print(d.groupby(d.cash.gt(0).cumsum()).median(numeric_only=True).to_string())
    print(np.percentile(errors,[50,95,99]),len(errors))
    print(d.loc[d.residual_bp.abs().nlargest(4).index])
    print([x for x in disputes if not x['reference']])
    dump(OUT/'basis_meta.json',dict(inputs={str(p):sha(p) for p in refs+paths},dividends=DIV,
        holdout_minutes=len(errors),abs_bp=np.percentile(errors,[50,95,99]).tolist()))
if __name__=='__main__':main()
