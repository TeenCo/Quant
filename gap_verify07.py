"""Cross-check raw executions against independently aggregated trade files."""
from gap_spot07 import *
from reduce07 import dump

def verify():
    events=pd.read_csv(OUT/'spot_15m.csv')
    days=pd.read_csv(OUT/'spot_days.csv')
    assert len(days)==18 and len(events)==18*96
    patches=[]
    for row in days.itertuples():
        s,day=row.symbol,row.day
        assert sha(OUT/f'{s}-aggTrades-{day}.zip')==row.sha256
        selected=events[(events.symbol==s)&(events.day==day)]
        assert selected.trades.sum()==row.trades==row.last_id-row.first_id+1
        needs=selected[(selected.candle_disagrees==1)|(selected.status=='truncated')]
        if needs.empty:continue
        p=OUT/f'{s}-trades-{day}.zip'
        assert sha(p)==Path(str(p)+'.CHECKSUM').read_text().split()[0]
        a=pd.read_csv(p,header=None,usecols=range(6))
        a.columns=['id','p','q','quote','ms','maker']
        assert len(a)==row.trades and a.id.iloc[0]==row.first_id and a.id.iloc[-1]==row.last_id
        assert a.id.diff().iloc[1:].eq(1).all() and a.ms.is_monotonic_increasing
        assert a.maker.dtype==bool and (a.q>0).all()
        a['buy']=a.q.where(~a.maker,0)
        a['buy_quote']=a.quote.where(~a.maker,0)
        z=a.groupby(a.ms//900000*15).agg(o=('p','first'),h=('p','max'),l=('p','min'),c=('p','last'),
             volume=('q','sum'),turnover=('quote','sum'),trades=('id','size'),buy=('buy','sum'),buy_quote=('buy_quote','sum'),
             first_ms=('ms','first'),last_ms=('ms','last'))
        cols=['o','h','l','c','volume','trades']
        g=selected[selected.active==1].set_index('t')
        np.testing.assert_array_equal(z.index,g.index)
        np.testing.assert_allclose(z[cols],g[cols],rtol=0,atol=1e-7)
        for t in needs.t:
            if t in z.index:patches.append(dict(symbol=s,t=int(t),**z.loc[t].to_dict(),sha256=sha(p)))
        print(s,day,len(a),flush=True)
    table(OUT/'verified_patch.csv',patches)
    print(len(patches),int(days.trades.sum()))
    dump(OUT/'spot_proof.json',{p:sha(OUT/p) for p in ['spot_days.csv','spot_15m.csv','verified_patch.csv']})

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    verify()
