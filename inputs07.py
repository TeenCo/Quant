"""Aligned raw-input reader. Values are observed by bar end, not at that bar's open."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from prepare07 import HOME,BASE,checked,sha,ACTIVE_MINUTES,SYMBOLS

class Prepared:
    def __init__(self,s,root=HOME/'raw'):
        if s not in SYMBOLS:raise ValueError(s)
        self.s=s
        self.path=root/s
        self.meta=json.loads((self.path/'manifest.json').read_text())
        if self.meta['symbol']!=s or sha('prepare07.py')!=self.meta['source']:
            raise ValueError('Rebuild prepared inputs')
        self.events=[]
        self.edges=[0]
        if s=='EURUSD':
            for name in sorted(k for k in self.meta['files'] if k.endswith('.npy')):
                v=np.load(self.verified(name),mmap_mode='r',allow_pickle=False)
                self.events.append(v)
                self.edges.append(self.edges[-1]+len(v))

    def verified(self,name):
        p=self.path/name
        if sha(p)!=self.meta['files'][name]:raise ValueError(f'Corrupt {name}')
        return p

    def observed(self,f):
        if f not in ACTIVE_MINUTES:raise ValueError(f)
        if sha(BASE/f'{self.s}_{f}.csv')!=self.meta['frames'][f]['checked_sha256']:
            raise ValueError('Source changed')
        df=pd.read_csv(self.verified(f+'.csv'),float_precision='round_trip')
        return df

    def at_decisions(self,f):
        # Exclude event offsets and raw observation times from numeric feature inputs.
        from features07 import eligibility,source
        frame=self.observed(f)
        ok=eligibility(source(self.s,f)) & frame.valid.shift(2,fill_value=False).to_numpy()
        if self.s=='EURUSD' and f=='1w':ok=np.zeros(len(frame),dtype=bool)
        data=frame.drop(columns=['start_s','end_s','valid','event_start','event_stop',
                                 'first_ms','last_ms'],errors='ignore').shift(2)
        data.loc[~ok,:]=np.nan
        return data

    def quote_slice(self,first,stop):
        """Half-open offsets in the observed EURUSD table, including month crossings."""
        if not self.events or not 0<=first<stop<=self.edges[-1]:raise ValueError('Quote range')
        i=int(np.searchsorted(self.edges,first,side='right'))-1
        pieces=[]
        while first<stop:
            end=min(stop,self.edges[i+1])
            pieces.append(self.events[i][first-self.edges[i]:end-self.edges[i]])
            first=end
            i+=1
        return pieces[0] if len(pieces)==1 else np.concatenate(pieces)

def verify():
    summary={}
    for s in SYMBOLS:
        prepared=Prepared(s)
        for i,v in enumerate(prepared.events):
            assert (np.diff(v['ms'])>=0).all()
            assert (v['bid']<=v['ask']).all()
            assert (v['bid_volume']>0).all() and (v['ask_volume']>0).all()
            if i:assert v['ms'][0]>=prepared.events[i-1]['ms'][-1]
        for f in ACTIVE_MINUTES:
            df=prepared.observed(f)
            b=checked(s,f)
            np.testing.assert_array_equal(df.start_s,b.start*60)
            np.testing.assert_array_equal(df.end_s,b.end*60)
            for name in ['o','h','l','c','observed']:
                np.testing.assert_allclose(df[name],b[name],rtol=1e-12,atol=1e-12)
            if s=='EURUSD':
                assert (df.event_stop-df.event_start==df.updates).all()
                assert df.event_start.iloc[0]>=0 and df.event_stop.iloc[-1]<=prepared.edges[-1]
                for r in df.itertuples():
                    first=prepared.quote_slice(r.event_start,r.event_start+1)[0]
                    last=prepared.quote_slice(r.event_stop-1,r.event_stop)[0]
                    assert first['ms']==r.first_ms and last['ms']==r.last_ms
                    assert r.start_s*1000<=r.first_ms<=r.last_ms<r.end_s*1000
                    assert first['bid']/1e5==r.o and last['ask']/1e5==r.ac
                    assert last['bid_volume']==np.float32(r.bid_size) and last['ask_volume']==np.float32(r.ask_size)
            elif s=='AAPL':
                assert (df.shares>0).all()
            else:
                assert (df.buy_base<=df.base+1e-8).all() and (df.buy_quote<=df.quote+1e-8).all()
            summary[s+'_'+f]={'bars':len(df),'usable':int(df.valid.sum()),'source_events':int(df.updates.sum()) if s=='EURUSD' else int(df.observed.sum())}
        print(s,'verified',flush=True)
    (HOME/'raw_audit.json').write_text(json.dumps(summary,indent=2))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    verify()

