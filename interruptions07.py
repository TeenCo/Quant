"""Retrospective attribution only. Preserve every original warning and trade."""
from collections import Counter
from reconciled07 import (OUT, pd, np, plan, states, probes, exposure, digest, dump, table, sha, json)
from replay_reconciled07 import ReconciledReplay07
from prepare07 import checked
from gap_sources07 import DAYS
from rebuild_spot07 import spot_dir

NOTICES=[
    "https://www.binance.com/en/support/announcement/detail/f5e4c4bca0e440e8b832494faf74016e",
    "https://www.binance.com/en-ZA/support/announcement/detail/b026ae47a3ab4335990d1c2f92aaeb29",
    "https://www.binance.com/es-LA/support/announcement/detail/38b072b7f1004812a16f9bbd53206ca7",
    "https://www.binance.com/en/support/announcement/detail/aad7639a0ed9424bad585b508a61a433",
    "https://www.binance.com/en/support/announcement/detail/089d56ca6d0c4d66b6e2d4ee065e2b19",
    "https://www.binance.com/en/support/announcement/detail/1ff4855808344ad49265ea14a03b32bb",
    "https://www.binance.com/fr-AF/support/announcement/detail/8acdc6f4ce0e43c6a402475d35ce41ac",
    "https://www.binance.com/en/support/announcement/detail/3ef1861772a44c67acc2c9f5ec9f87e4",
    "https://www.binance.com/en/support/announcement/detail/f72eb94584fa47a586127ff5149ef83c"
]
REOPEN=['07:00','18:00','03:00','05:00','03:30','04:30','08:45','06:30','09:00']

def events():
    proof=json.loads((OUT/'spot_proof.json').read_text())
    assert sha(OUT/'spot_days.csv')==proof['spot_days.csv']
    d=pd.read_csv(OUT/'spot_days.csv')
    rows=[]
    for day,clock,url in zip(DAYS,REOPEN,NOTICES,strict=True):
        a=d[d.day==day]
        assert len(a)==2 and set(a.symbol)=={'BTCUSDT','ETHUSDT'}
        reopen=pd.Timestamp(day+' '+clock,tz='UTC').value//1000000
        assert (a.after_ms-reopen).between(0,3000).all()
        assert a.before_ms.max()-a.before_ms.min()<3000
        for r in a.itertuples():
            rows.append(dict(symbol=r.symbol,day=day,last_ms=r.before_ms,first_ms=r.after_ms,
                resume_utc=clock,reason='temporary_maintenance' if day in ('2020-12-21','2021-02-11') else 'scheduled_upgrade',
                notice=url))
    return rows

def bar_causes(key,t,events,disputes):
    _,s,f=key.split('_')
    rows=[]
    b=checked(s,f) if not s.endswith('USDT') else pd.read_csv(spot_dir(s,f)/'bars.csv')
    np.testing.assert_array_equal(b.start*60,t.bars[:,14])
    for i in np.flatnonzero(t.bars[:,2]):
        r=b.iloc[i]
        start,end=int(r.start),int(r.end)
        causes=set()
        evidence=[]
        if i>=2 and b.c[i]==b.c[i-1]==b.c[i-2]:causes.add('repeated_close')
        if s.endswith('USDT'):
            start0=int(b.end.iloc[i-1]) if r.gap and i else start
            for event in events:
                if event['symbol']!=s:continue
                last,first=event['last_ms'],event['first_ms']
                if last>=end*60000 or first<=start0*60000:continue
                if r.gap and first<(start+15)*60000:causes.add('reopening')
                if not r.complete and first>start*60000:causes.add('shortened')
                evidence.append(event['day'])
            assert evidence and causes and (r.gap or not r.complete),(key,i)
        elif s=='AAPL':
            missing=disputes[disputes.t.between(start,end-1)]
            assert len(missing)==r.expected-r.observed and (len(missing) or causes)
            causes.update(missing.classification)
            evidence=list(map(str,missing.t))
        else:
            if r.max_silence_ms>300000:causes.add('quiet_quotes')
            if not r.available or r.missing_close:causes.add('missing_quote_endpoint')
            if r.gap:causes.add('session_gap')
            assert causes
            evidence=[str(start)]
        rows.append(dict(key=key,index=int(i),start=start,end=end,causes='+'.join(sorted(causes)),evidence='|'.join(evidence)))
    return rows

def attribute(trace,flags,causes):
    exits=np.flatnonzero(trace[:,3])
    entries=trace[exits,7].astype(int)
    cs=np.r_[0,np.cumsum(flags)]
    counts=Counter()
    for k in np.flatnonzero(cs[exits+1]!=cs[entries]):
        parts=set()
        for i in range(entries[k],exits[k]+1):
            for reason in causes.get(i,()):
                if reason=='reopening':
                    reason='entry_after_break' if i==entries[k] else 'held_across_break'
                parts.add(reason)
        assert parts
        counts['+'.join(sorted(parts))]+=1
    return counts

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    notices=events()
    table(OUT/'interruptions.csv',notices)
    disputes=pd.read_csv(OUT/'aapl_disputes.csv')
    ledger=pd.read_csv(OUT/'replayed.csv')
    spec,pol=plan()
    rows=[]
    bars=[]
    overall=Counter()
    for key,s,f in spec['cells']:
        runner=ReconciledReplay07(key)
        t=runner.tape
        issues=bar_causes(key,t,notices,disputes)
        bars.extend(issues)
        reasons={r['index']:r['causes'].split('+') for r in issues}
        active={r.rule:r for r in ledger[ledger.key==key].itertuples()}
        x=runner.values
        st=states(t.bars,runner.eligible,t.regimes)
        for name,_,signal in probes(x[:,:366],x[:,366:],runner.eligible,st,pol):
            if name not in active:continue
            r=active.pop(name)
            counts=Counter()
            if r.suspect_trades:
                out,tr=runner.engine.execute(signal,True)
                assert digest(exposure(tr,signal)[0])==r.path_sha
                counts=attribute(tr,t.bars[:,2],reasons)
                assert sum(counts.values())==r.suspect_trades==out['suspect_trades']
            overall.update(counts)
            category='clear'
            if counts:
                if s.endswith('USDT'):category='exchange_interruption'
                elif s=='AAPL':category='source_issue'
                else:category='quote_availability'
            rows.append(dict(key=key,rule=name,path_sha=r.path_sha,category=category,
                suspect=int(r.suspect_trades),causes=json.dumps(counts,sort_keys=True)))
        assert not active
        print(key,len(rows),flush=True)
    assert len(rows)==len(ledger) and sum(overall.values())==ledger.suspect_trades.sum()
    table(OUT/'bar_causes.csv',bars)
    table(OUT/'path_causes.csv',rows)
    summary=dict(paths=Counter(r['category'] for r in rows),occurrences=overall,
                 hashes={p:sha(OUT/p) for p in ['basis.csv','basis_meta.json','aapl_disputes.csv',
                 'replay.json','interruptions.csv','bar_causes.csv','path_causes.csv']})
    dump(OUT/'attribution.json',summary)
    print(summary['paths'],overall)
if __name__=='__main__':main()
