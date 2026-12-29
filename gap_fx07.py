"""Direct Dukascopy observations versus the archived quote stream. No backfill."""
from gap_sources07 import *
from inputs07 import Prepared
import pandas as pd
from reduce07 import dump
from functools import lru_cache

@lru_cache(None)
def candle(day,side):
    p=OUT/f'{day}-{side}.bi5'
    if not p.exists() or not p.stat().st_size:return None
    d=np.frombuffer(lzma.decompress(p.read_bytes()),dtype='>u4,>u4,>u4,>u4,>u4,>f4')
    assert (d['f0']%60==0).all() and (np.diff(d['f0'].astype(int))>0).all()
    return {int(r[0]//60):list(map(int,r.tolist()[1:5])) for r in d if r[5]>0}

def main():
    prep=Prepared('EURUSD')
    rows=[]
    disputed=set(hours())
    for r in checked('EURUSD','1d').itertuples():
        if r.missing_close:disputed.update(range((r.last+1)//60,(r.end-1)//60+1))
    for h in sorted(disputed):
        d=datetime.fromtimestamp(h*3600,timezone.utc)
        path=OUT/f'{h}.bi5'
        values=[]
        start=h*3600000
        for part in prep.events:
            i,j=np.searchsorted(part['ms'],[start,start+3600000])
            if i<j:values.append(part[i:j])
        local=np.concatenate(values) if values else np.empty(0,dtype=prep.events[0].dtype)
        tick='unavailable'
        n=-1
        if path.exists() and path.stat().st_size:
            data=np.frombuffer(lzma.decompress(path.read_bytes()),dtype='>u4,>u4,>u4,>f4,>f4')
            n=len(data)
            assert np.all(data['f0']<3600000) and np.all(data['f1']>=data['f2'])
            exact=n==len(local) and all(np.array_equal(data[f'f{i}'],a) for i,a in
                  enumerate([local['ms']-start,local['ask'],local['bid']]))
            tick='match' if exact else 'conflict'
        sides={}
        for side in ['bid','ask']:
            ref=candle(d.date(),side.upper())
            if ref is None:
                sides[side]='unavailable'
                continue
            anchor=d.hour*60
            actual={}
            minutes=(local['ms']-start)//60000
            for k in np.unique(minutes):
                v=local[side][minutes==k]
                actual[int(k)+anchor]=[int(v[0]),int(v[-1]),int(v.min()),int(v.max())]
            expected={k:v for k,v in ref.items() if anchor<=k<anchor+60}
            sides[side]='match' if actual==expected and actual else ('empty' if not actual and not expected else 'conflict')
        rows.append(dict(hour=h,utc=d.isoformat(),local=len(local),direct=n,tick=tick,**sides))
    table(OUT/'fx_hours.csv',rows)
    df=pd.DataFrame(rows)
    print(df.groupby(['tick','bid','ask']).size())
    print(df[df.tick=='conflict'].head())
    print('both sides or ticks',((df.tick=='match')|((df.bid=='match')&(df.ask=='match'))).sum())
if __name__=='__main__':main()
