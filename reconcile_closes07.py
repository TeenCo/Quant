"""Audit only. No replacement prices, trading or registration changes."""
import json
import lzma
from pathlib import Path
from gap_equity07 import base, duckdb
from gap_fx07 import Prepared, candle
from review_veto07 import OUT, DEST, RUN, SEAL, build_id, np, pd, checked, sha, dump, table
from prepare07 import LO, HI

RESULT = DEST/'endpoints'


def stamp(ms):
    return pd.Timestamp(int(ms),unit='ms',tz='UTC').isoformat()


def verify_ticks(local,raw,start):
    direct = np.frombuffer(lzma.decompress(raw),dtype='>u4,>u4,>u4,>f4,>f4')
    assert len(direct)==len(local)>0
    for field,col in [('f0',local['ms']-start),('f1',local['ask']),('f2',local['bid'])]:
        np.testing.assert_array_equal(direct[field],col)
    assert direct['f0'].max()<3540000
    return len(direct)


def quote(prep,t,sources):
    end = (t+1)*60000
    assert end%3600000==0
    start = end-3600000
    windows = []
    left,right = [],[]
    for part in prep.events:
        i,j = np.searchsorted(part['ms'],[start,end])
        if i<j:
            windows.append(part[i:j])
        if j:
            left.append(part[j-1])
        if j<len(part):
            right.append(part[j])
    before = max(left,key=lambda x:x['ms'])
    after = min(right,key=lambda x:x['ms'])
    age = end-int(before['ms'])
    assert age>60000 and int(after['ms'])>=end
    files = []
    if windows:
        path = OUT/f'{t//60}.bi5'
        files.append(path)
        n = verify_ticks(np.concatenate(windows),path.read_bytes(),start)
        reason = 'no_update_direct_ticks'
    else:
        day = stamp(start)[:10]
        for side in ('BID','ASK'):
            files.append(OUT/f'{day}-{side}.bi5')
            data = candle(day,side)
            assert data and not any(k in data for k in range(t%1440-59,t%1440+1))
        n = 0
        reason = 'silent_hour_both_candle_sides'
    for p in files:
        assert sha(p) in set(sources.loc[sources.name==p.name,'sha256'])
    return dict(result=reason,last_ms=int(before['ms']),next_ms=int(after['ms']),
        age_seconds=age/1000,direct_ticks=n,last_bid=float(before['bid'])/1e5,
        last_ask=float(before['ask'])/1e5,evidence='|'.join(p.name for p in files))


def apple(times):
    df,paths = base('AAPL')
    meta = json.loads((OUT/'basis_meta.json').read_text())['inputs']
    assert all(sha(p)==h for p,h in meta.items())
    path = paths[0].parent/'daily.json'
    day = json.loads(path.read_text())['chart']['result'][0]
    assert day['meta']['symbol']=='AAPL'
    closes = {stamp(s*1000)[:10]:float(c) for s,c in zip(day['timestamp'],
        day['indicators']['quote'][0]['close'],strict=True) if LO<=s<HI and c is not None}
    disputes = pd.read_csv(OUT/'aapl_disputes.csv').set_index('t')
    assert len(disputes)==101
    rows = []
    for t in times:
        date = stamp(t*60000)[:10]
        ref = Path('market_data/history/minutes/AAPL')/(date[:7]+'.parquet')
        assert str(ref) in meta
        result = duckdb.execute('select close from read_parquet(?) where t=? and source=?',
                                [str(ref),t,'pitrading']).fetchall()
        assert len(result)==1
        other = float(result[0][0])
        candidates = sorted(df.loc[df.t==t,'c'].tolist())
        r = disputes.loc[t]
        assert len(candidates)==r['rows'] and r.reference==1 and date==r.day
        rows.append(dict(t=t,utc=stamp(t*60000),result=r.classification,
            primary_rows=len(candidates),primary_closes=json.dumps(candidates),
            alternate_minute=other,basis_factor=r.factor,daily_reference=closes[date],
            scaled_vs_daily_bp=(other*r.factor/closes[date]-1)*10000))
    return rows,path


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert SEAL.read_text().strip()==build_id()
    assert sha(OUT.parent/'run_v1'/'manifest.json')==RUN
    files = [DEST/'events.csv',DEST/'report.json',OUT/'attribution.json',
             OUT/'aapl_disputes.csv',OUT/'basis_meta.json',OUT/'sources.csv',
             OUT/'fx_alt.csv',OUT/'fx_minutes.csv',DEST/'direct_retry.csv',
             OUT.parent/'raw'/'EURUSD'/'manifest.json',Path(__file__)]
    audit = json.loads((DEST/'report.json').read_text())
    assert audit['run']==RUN and audit['hashes']['events.csv']==sha(files[0])
    attribution = json.loads((OUT/'attribution.json').read_text())
    for name in ('basis_meta.json','aapl_disputes.csv'):
        assert sha(OUT/name)==attribution['hashes'][name]
    e = pd.read_csv(files[0]).query('missing==1').copy()
    e['t'] = e.end_minute-1
    assert len(e)==34 and not e.duplicated(['key','t']).any()
    assert ((e.t*60>=LO)&(e.t*60<HI)&(e.mark==1)).all()
    e['symbol'] = e.key.str.split('_').str[1]
    times = lambda s: sorted(set(e.loc[e.symbol==s,'t']))
    equity,path = apple(times('AAPL'))
    files.append(path)
    sources = pd.concat([pd.read_csv(p) for p in files[5:9]])
    prep = Prepared('EURUSD')
    fx = []
    for t in times('EURUSD'):
        details = quote(prep,t,sources)
        files.extend(OUT/name for name in details['evidence'].split('|'))
        fx.append(dict(t=t,utc=stamp(t*60000),**details))
    endpoints = {a['t']:a for a in equity+fx}
    assert (len(equity),len(fx),len(endpoints))==(7,6,13)
    rows = []
    for key,subset in e.groupby('key'):
        _,s,f = key.split('_')
        b = checked(s,f)
        for event in subset.itertuples(index=False):
            r = b.iloc[event.index]
            t = event.t
            assert r.end==t+1 and r.missing_close and r['last']<t
            assert (b.end-1).floordiv(1440).eq(t//1440).to_numpy().nonzero()[0][-1]==event.index
            data = endpoints[t]
            if s=='EURUSD':
                assert r['last']==data['last_ms']//60000
                np.testing.assert_allclose([r.c,r.ac],[data['last_bid'],data['last_ask']],rtol=0,atol=1e-12)
            rows.append(dict(key=key,index=event.index,t=t,utc=data['utc'],last_minute=int(r['last']),
                             result=data['result'],observed_endpoint=False))
    RESULT.mkdir(exist_ok=True)
    for name,data in [('aapl',equity),('eurusd',fx),('occurrences',rows)]:
        table(RESULT/(name+'.csv'),data)
    report = dict(occurrences=len(rows),minutes=len(endpoints),dates=len(set(t//1440 for t in endpoints)),
                  recovered=0,inputs={str(p):sha(p) for p in files},
                  hashes={p.name:sha(p) for p in RESULT.glob('*.csv')})
    dump(RESULT/'report.json',report)
    print([(a['utc'],a['direct_ticks'],a['age_seconds']) for a in fx])
    print([(a['utc'],a['primary_closes'],round(a['scaled_vs_daily_bp'],2)) for a in equity])
    print(len(rows),len(endpoints))


if __name__=='__main__':
    main()
