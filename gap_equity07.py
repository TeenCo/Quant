"""Independent AAPL coverage checks. Never splice prices across price bases."""
from gap_sources07 import OUT,checked,table,sha
from reconcile_screen import base,duckdb,MONTHS
import pandas as pd
import numpy as np
from pathlib import Path
from prepare07 import BASE,json

def main():
    bars=checked('AAPL','1d')
    df,paths=base('AAPL')
    primary=json.loads((BASE/'AAPL.json').read_text())
    assert all(sha(p)==primary['inputs'][str(p)] for p in paths)
    refs=[Path('market_data/history/minutes/AAPL')/(m+'.parquet') for m in MONTHS]
    alt=duckdb.execute('select * from read_parquet(?) order by t',[list(map(str,refs))]).df()
    assert alt.t.is_unique and set(alt.source)=={'pitrading'}
    ref=alt.set_index('t')
    rows=[]
    for b in bars[~bars.complete].itertuples():
        t=np.arange(b.start,b.end)
        a=df[df.t.between(b.start,b.end-1)]
        clean=a.drop_duplicates('t',keep=False).set_index('t')
        assert len(clean)==b.observed
        other=ref.reindex(t)
        common=other.loc[clean.index,'close'].dropna()
        bp=(clean.loc[common.index,'c']/common-1)*10000
        for k in sorted(set(t)-set(clean.index)):
            sources=a[a.t==k]
            rows.append(dict(t=int(k),day=str(pd.Timestamp(k*60,unit='s').date()),primary_rows=len(sources),
                distinct_prices=len(sources.drop_duplicates()),reference_present=int(pd.notna(other.loc[k,'close'])),
                median_level_difference_bp=bp.median(),reference_sha=sha(Path('market_data/history/minutes/AAPL')/
                    (str(pd.Timestamp(k*60,unit='s').date())[:7]+'.parquet'))))
    table(OUT/'equity.csv',rows)
    d=pd.DataFrame(rows)
    print(d.groupby('primary_rows').reference_present.agg(['size','sum']),d.median_level_difference_bp.agg(['min','max']))

if __name__=='__main__':main()
