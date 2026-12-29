"""Cross-series features. Clock inputs use known schedules. All prices are as of a completed bar."""
from functools import lru_cache
import numpy as np
import pandas as pd
from features07_price import N,F,GROUPS,Features,div,flag,run,slope,windows
from prepare07 import checked,Series,load_series,ACTIVE_MINUTES
from screen_context import TICKS
from history_frames import sessions

FRAMES=list(ACTIVE_MINUTES)
PEERS={'BTCUSDT':('ETHUSDT','EURUSD'),'ETHUSDT':('BTCUSDT','EURUSD'),
       'AAPL':('BTCUSDT','ETHUSDT'),'EURUSD':('BTCUSDT','ETHUSDT')}

@lru_cache(None)
def source(s,f):
    b=checked(s,f)
    issues=Series(s,f,load_series(s,f)).issues
    b['clean']=[not issue for issue in issues]
    cols=[x for x in ('o','h','l','c','ao','ah','al','ac') if x in b]
    b.loc[~b.clean,cols]=np.nan
    return b

@lru_cache(None)
def calendar(s):
    cal=pd.DataFrame(sessions(s),columns=['anchor','length','week'])
    # Include the dates needed for the boundary calendar, never later prices.
    cal=cal[cal.anchor.between(26737920-8*1440,27305280+32*1440)].copy()
    day=pd.to_datetime(cal.anchor+cal.length-1,unit='m',utc=True)
    cal['month']=day.dt.year*100+day.dt.month
    cal['ordinal']=cal.groupby('month').cumcount()+1
    cal['last']=cal.month.ne(cal.month.shift(-1))
    cal['gap']=cal.anchor-(cal.anchor+cal.length).shift()
    cal['holiday']=((day.diff().dt.days>3)|((day.diff().dt.days>1)&(day.dt.weekday!=0))|
                    (day.diff().shift(-1).dt.days>3)|((day.diff().shift(-1).dt.days>1)&(day.dt.weekday!=4)))
    return cal.reset_index(drop=True)

def session_for(s,b):
    cal=calendar(s)
    k=cal.anchor.searchsorted(b.start,side='right')-1
    q=cal.iloc[k].reset_index(drop=True)
    assert ((q.anchor<=b.start)&(b.start<q.anchor+q.length)).all()
    return q

def clocks(s,f,b):
    put=Features(len(b))
    q=session_for(s,b)
    utc=pd.to_datetime(b.start,unit='m',utc=True)
    local=utc.dt.tz_convert('UTC' if s.endswith('USDT') else 'America/New_York')
    day=pd.to_datetime(q.anchor+q.length-1,unit='m',utc=True).dt.tz_localize(None).dt.normalize()
    mins=utc.dt.hour*60+utc.dt.minute
    angle=mins*2*np.pi/1440
    put.add('T01',utc.dt.hour,mins,local.dt.hour,day.dt.weekday,q.ordinal,day.dt.month,day.dt.quarter,
            (day.dt.day-1)//7+1,q.ordinal==1,q['last'],day.dt.days_in_month-day.dt.day,
            (day+pd.offsets.QuarterEnd(0)-day).dt.days,day.dt.weekday>=5,np.sin(angle),np.cos(angle))
    elapsed=b.start-q.anchor
    def hours(zone,a,z):
        hour=utc.dt.tz_convert(zone).dt.hour
        return (hour>=a)&(hour<z)
    london=hours('Europe/London',8,17)
    ny=hours('America/New_York',8,17)
    dst=local.map(lambda x:x.dst().total_seconds()/3600 if x.dst() else 0)
    put.add('T02',elapsed//ACTIVE_MINUTES[f],q.length-elapsed,elapsed/q.length,elapsed<60,
            q.length-elapsed<=60,q.gap,q.length<(390 if s=='AAPL' else 1440),
            q.holiday,dst,hours('Asia/Tokyo',9,18),london,ny,london&ny)
    return put.frame()

def lookup(data,keys):
    return data.reindex(np.asarray(keys)).reset_index(drop=True)

def session_features(s,f,b,out):
    d=source(s,'1d')
    w=source(s,'1w')
    cal=calendar(s)
    q=session_for(s,b)
    prev=pd.Series(cal.anchor.shift().values,index=cal.anchor)
    daily=lookup(d.set_index('start'),prev.reindex(q.anchor))
    weekly=lookup(w.set_index(session_for(s,w).week),q.week-7)
    dc=session_for(s,d)
    monthly=d.groupby(dc.month).agg(o=('o','first'),c=('c','last'),n=('c','count'))
    month_count=cal.groupby('month').size()
    good=monthly.n==month_count.reindex(monthly.index)
    mret=(monthly.c/monthly.o-1).where(good)
    prior_month=lookup(mret,q.month-np.where(q.month%100==1,89,1))
    minute=source(s,'15m')
    opening=lookup(minute.set_index('start'),q.anchor)
    current=b.c
    offset=b.start-q.anchor
    same=np.log(b.c/b.o).groupby(offset).transform(lambda a:a.shift().rolling(F).mean())
    if f=='1w':
        missing=pd.Series(np.nan,index=b.index)
        out.add('T03',*[missing]*4,weekly.h-weekly.l,weekly.c/weekly.o-1,prior_month,*[missing]*5,
                np.log(b.c/b.o)-same)
        return
    ok=b.clean.groupby(q.anchor).cummin() & (b.start.groupby(q.anchor).transform('first')==q.anchor)
    so=b.o.groupby(q.anchor).transform('first').where(ok)
    sh=b.h.groupby(q.anchor).cummax().where(ok)
    sl=b.l.groupby(q.anchor).cummin().where(ok)
    br=flag(current>opening.h,current,opening.h)-flag(current<opening.l,current,opening.l)
    out.add('T03',current-daily.h,current-daily.l,current-daily.c,daily.c/daily.o-1,
            weekly.h-weekly.l,weekly.c/weekly.o-1,prior_month,br,opening.h-opening.l,current/so-1,sh,sl,
            np.log(b.c/b.o)-same)

def higher(s,f,b,out):
    if f=='1w' or (s=='EURUSD' and f=='1d'):return
    frame=FRAMES[FRAMES.index(f)+1]
    h=source(s,frame)
    r=np.log(h.c).diff()
    trend=np.log(h.c/h.c.shift(3)).where(h.c.rolling(F).count()==F)
    vol=r.rolling(N).std(ddof=0)
    ran=(h.h-h.l)/h.o
    burst=ran.rolling(3).mean()>1.5*ran.shift(3).rolling(10).mean()
    efficiency=r.rolling(6).sum().abs()/r.abs().rolling(6).sum().clip(lower=1e-12)
    regime=pd.Series(np.select([burst,efficiency>=.6],[1.,2.],default=3.)).where(ran.rolling(13).count()==13)
    hi=h.h.shift().rolling(N).max()
    lo=h.l.shift().rolling(N).min()
    br=flag(h.c>hi,h.c,hi)-flag(h.c<lo,h.c,lo)
    idx=h.end.searchsorted(b.end,side='right')-1
    prev=lookup(h,idx)
    delay=(b.end-prev.end)*60
    ok=(delay<=ACTIVE_MINUTES[frame]*60)&prev.c.notna()
    def past(x):return lookup(x,idx).where(ok)
    move=past(trend)
    direction=np.sign(move)*np.sign(np.log(b.c).diff(3))
    out.add('T04',move,past(vol),past(regime),(b.c-prev.h).where(ok),(b.c-prev.l).where(ok),
            past(r),past(br),flag(direction>0,direction),flag(direction<0,direction),
            div(np.log(b.c).diff().rolling(N).std(ddof=0),past(vol)),delay.where(ok))

def children(s,f,b,out):
    if f=='15m':return
    a=source(s,'15m')
    k=b.start.searchsorted(a.start,side='right')-1
    mask=(k>=0)&(a.end.to_numpy()<=b.end.to_numpy()[k])
    x=a[mask].copy()
    x['parent']=k[mask]
    x['r']=np.log(x.c/x.o)
    x['sq']=x.r**2
    x['sign']=np.sign(x.r)
    x['range']=x.h-x.l
    x['length']=x.r.abs()
    g=x.groupby('parent')
    agg=g.agg(n=('r','count'),sd=('r','std'),direction=('sign','mean'),maximum=('range','max'),
              total=('range','sum'),first=('r','first'),last=('r','last'),
              movement=('r','sum'),length=('length','sum'),variance=('sq','sum')).reindex(b.index)
    ok=(agg.n*15==b.expected)&b.clean
    def location(col,how):
        # Pandas rejects idxmax on an entirely missing group.
        v=x.dropna(subset=[col])
        ix=getattr(v.groupby('parent')[col],how)()
        return (ix-x.index.to_series().groupby(x.parent).min().reindex(ix.index)).reindex(b.index)/(agg.n-1)
    out.add('T05',*[v.where(ok) for v in (agg.sd,agg.direction,div(agg.maximum,agg.total),
            location('h','idxmax'),location('l','idxmin'),-np.sign(agg['first']*agg['last']),
            div(agg.movement.abs(),agg.length),agg.variance)])

def paired(b,peer):
    # Both endpoints must match. A previous close must also share its clock.
    p=lookup(peer.set_index('start'),b.start)
    return p.c.where(p.end==b.end)

def peers(s,f,b,out):
    first,second=[source(sym,f) for sym in PEERS[s]]
    c=b.c
    p=paired(b,first).where(c.notna())
    y=np.log(p).diff()
    x=np.log(c).diff().where(y.notna())
    ratio=c/p
    spread=np.log(ratio)
    gap=spread-spread.rolling(N).mean()
    phi=div(spread.rolling(N).cov(spread.shift()),spread.shift().rolling(N).var())
    out.add('X01',y,x-y,ratio,spread,spread.diff(),div(gap,spread.rolling(N).std()),
            spread.rolling(N).rank(pct=True),slope(spread),run(flag(gap>0,gap))+run(flag(gap<0,gap)),
            flag(gap*gap.shift()<0,gap,gap.shift()).rolling(N).sum(),
            -np.log(2)/np.log(phi.where((phi>0)&(phi<1))))
    cov=x.rolling(N).cov(y)
    corr=x.rolling(N).corr(y)
    beta=div(cov,y.rolling(N).var()).shift()
    residual=x-beta*y
    def cond(down):
        cond=(y<0) if down else (y>0)
        return x.where(cond).rolling(N,min_periods=3).corr(y.where(cond)).where(corr.notna())
    # Average ranks handle ties within each paired window.
    def ranks(v):
        a=pd.DataFrame(windows(v)).rank(axis=1).to_numpy()
        d=a-a.mean(axis=1)[:,None]
        norm=np.linalg.norm(d,axis=1)
        return d/np.where(norm==0,np.nan,norm)[:,None]
    rankcorr=(ranks(x)*ranks(y)).sum(axis=1)
    hedge=div(np.log(c).where(p.notna()).rolling(N).cov(np.log(p)),np.log(p).rolling(N).var()).shift()
    out.add('X02',cov,corr,corr.abs(),rankcorr,cond(True),cond(False),corr.diff(),corr.rolling(N).std(),
            beta,residual,residual.rolling(N).std(),hedge,residual.rolling(F).sum())
    def shock(v):return flag(v.abs()>2*v.rolling(N).std().shift(),v,v.rolling(N).std().shift())
    a,d=shock(x),shock(y)
    joint=a*d
    def breakout(v):
        hi=v.shift().rolling(N).max()
        lo=v.shift().rolling(N).min()
        return flag(v>hi,v,hi)-flag(v<lo,v,lo)
    out.add('X03',y.rolling(F).sum().shift(),d.shift(),x*np.sign(y.shift()),breakout(c)*breakout(p),
            flag(x*y<0,x,y),x.rolling(N).corr(y.shift()),(x-y).diff(),joint,
            div(joint.rolling(N).sum(),d.rolling(N).sum()),div(x.rolling(N).cov(y.shift()),y.shift().rolling(N).var()).shift())
    other=paired(b,second)
    z=np.log(other).diff()
    basket=(y+z)/2
    own=x.where(basket.notna())
    cross=pd.concat([own,y,z],axis=1)
    rank=cross.rank(axis=1).iloc[:,0]
    breadth=sum(flag(v>v.rolling(N).mean(),v,v.rolling(N).mean()) for v in [c,p,other])/3
    advance=(flag(x>0,x)+flag(y>0,y)+flag(z>0,z))/3
    factor=div(own.rolling(N).cov(basket),basket.rolling(N).var()).shift()
    # Fit the leading axis on lagged three-asset returns only.
    past=np.stack([windows(v.shift()) for v in (own,y,z)],axis=2)
    valid=np.isfinite(past).all(axis=(1,2))&own.notna().to_numpy()
    pc=np.full(len(c),np.nan)
    if valid.any():
        mu=past[valid].mean(axis=1)
        centered=past[valid]-mu[:,None,:]
        eig,axes=np.linalg.eigh(centered.transpose(0,2,1)@centered)
        axis=axes[:,:,2]
        current=cross.to_numpy()[valid]-mu
        pc[valid]=np.where(eig[:,2]>eig[:,1],current[:,0]-(axis*current).sum(axis=1)*axis[:,0],np.nan)
    out.add('X04',basket,rank,breadth,advance,cross.std(axis=1,skipna=False),(shock(y)+shock(z))/2,
            factor,pc,own-factor*basket)

def fx(b,out):
    bid,ask=b.c,b.ac
    sp=ask-bid
    mid=(bid+ask)/2
    out.add('Q01',bid,ask,mid,sp,b.ao-b.o,sp/TICKS['EURUSD'],sp/mid,sp.diff(),
            sp.rolling(N).rank(pct=True),div(sp,sp.shift().rolling(N).mean()),
            np.log(bid).diff()-np.log(ask).diff(),div(sp,b.h-b.l),
            div(sp/mid,np.log(mid).diff().rolling(N).std()))

def context_features(s,f,b):
    out=Features(len(b))
    session_features(s,f,b,out)
    higher(s,f,b,out)
    children(s,f,b,out)
    peers(s,f,b,out)
    if s=='EURUSD':fx(b,out)
    return out.frame()

