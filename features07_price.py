"""Causal OHLC kernels. Output indexed by last observed candle, before decision lag."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

CAT=Path('round07_catalogue.json')
GROUPS={g['id']:g['items'] for g in json.loads(CAT.read_text())['groups']
        if g['source'] in ('OHLC','Clock','Join','FX')}
N,F=12,4

class Features:
    def __init__(self,n):
        self.n=n
        self.values={}
    def add(self,key,*values):
        names=GROUPS[key]
        if len(values)!=len(names):raise ValueError((key,len(values),len(names)))
        for k,v in zip(names,values):
            if k in self.values:raise ValueError(k)
            x=np.asarray(v,dtype='float64')
            if x.shape!=(self.n,):raise ValueError((key,k,x.shape))
            self.values[k]=np.where(np.isfinite(x),x,np.nan)
    def frame(self):
        return pd.DataFrame(self.values)

def div(x,y):
    return x/y.where(y.abs()>1e-14)

def flag(condition,*sources):
    v=condition.astype(float)
    for x in sources:v=v.where(x.notna())
    return v

def ema(x,n):
    # Re-seed after every unavailable observation.
    y=x.groupby(x.isna().cumsum()).ewm(span=n,adjust=False,min_periods=n).mean()
    return y.droplevel(0).reindex(x.index)

def age(hit):
    t=pd.Series(np.arange(len(hit)),dtype=float)
    return (t-t.where(hit==1).groupby(hit.isna().cumsum()).ffill()).where(hit.notna())

def run(hit):
    return hit.groupby(hit.ne(1).cumsum()).cumsum().where(hit.notna())

def windows(x,n=N):
    return np.lib.stride_tricks.sliding_window_view(np.r_[np.full(n-1,np.nan),np.asarray(x,float)],n)

def slope(x,n=N):
    t=np.arange(n)-(n-1)/2
    return pd.Series(windows(x,n)@(t/(t@t)))

def entropy(p):
    return -p*p.clip(lower=1e-16).map(np.log)

def adaptive(c,h,l):
    # Kaufman efficiency, local-level filter and parabolic SAR, all reset on gaps.
    alpha=(div(c.diff(N).abs(),c.diff().abs().rolling(N).sum())*(2/3-2/31)+2/31)**2
    data=np.full((3,len(c)),np.nan)
    start=0
    for i,(p,hi,lo,a) in enumerate(zip(c,h,l,alpha)):
        if not np.isfinite(p):
            start=i+1
            continue
        if i==start:
            k=level=p
            variance=1.
            up=True
            sar,extreme,acc=lo,hi,.02
            oldlo=lastlo=lo
            oldhi=lasthi=hi
        else:
            prior=sar+acc*(extreme-sar)
            sar=min(prior,lastlo,oldlo) if up else max(prior,lasthi,oldhi)
            if (up and lo<sar) or (not up and hi>sar):
                up=not up
                sar,extreme,acc=extreme,hi if up else lo,.02
            elif (up and hi>extreme) or (not up and lo<extreme):
                extreme=hi if up else lo
                acc=min(.2,acc+.02)
            oldlo,lastlo=lastlo,lo
            oldhi,lasthi=lasthi,hi
        variance+=1/N**2
        gain=variance/(1+variance)
        level+=gain*(p-level)
        variance*=1-gain
        if np.isfinite(a):k+=a*(p-k)
        data[:,i]=k,level,p-sar
    return [pd.Series(x).where(c.rolling(N).count()==N) for x in data]

def supertrend(c,mid,atr):
    result=np.full(len(c),np.nan)
    last=np.nan
    for i,(p,m,a) in enumerate(zip(c,mid,atr)):
        if not np.isfinite(a):
            last=np.nan
            continue
        hi,lo=m+3*a,m-3*a
        if not np.isfinite(last):up=True
        else:
            if last<=upper:hi=min(upper,hi)
            if last>=lower:lo=max(lower,lo)
            up=p>=lo if up else p>hi
        upper,lower,last=hi,lo,p
        result[i]=p-(lo if up else hi)
    return pd.Series(result)

def prices(b,tick):
    o,h,l,c=b.o,b.h,b.l,b.c
    out=Features(len(c))
    put=out.add
    prev=c.shift()
    x=np.log(c)
    r=x.diff()
    d=c.diff()
    body=c-o
    size=body.abs()
    span=h-l
    mid=(h+l)/2
    typ=(h+l+c)/3
    top=np.maximum(c,o)
    bottom=np.minimum(c,o)
    upper=h-top
    lower=bottom-l
    put('P01',o,h,l,c,mid,typ,(o+h+l+c)/4,(h+l+2*c)/4,prev,x)
    gap=o-prev
    put('P02',d/prev,r,body/o,gap/prev,(h-o)/o,(l-o)/o,(c-h)/h,(c-l)/l,d/tick,r.abs(),r*r.abs())
    frac=div(size,span)
    put('P03',body,size,span,frac,upper,lower,div(upper,span),div(lower,span),
        div(upper-lower,span),div(o-l,span),div(c-l,span),(o+c)/2-mid)
    ph,pl=h.shift(),l.shift()
    def pair(cond):return flag(cond,c,prev)
    engulf=(top>=top.shift())&(bottom<=bottom.shift())
    overlap=lambda a,z:(np.minimum(a,a.shift())-np.maximum(z,z.shift())).clip(lower=0)
    put('P04',pair(h>ph),pair(l>pl),pair(h<ph),pair(l<pl),pair((h-ph).abs()<tick/2),
        pair((l-pl).abs()<tick/2),pair((h<=ph)&(l>=pl)),pair((h>ph)&(l<pl)),
        pair(engulf&(body>0)&(body.shift()<0)),pair(engulf&(body<0)&(body.shift()>0)),
        overlap(top,bottom),overlap(h,l),pair(gap>0),pair(gap<0),
        div((o-l).where(gap>0,h-o),gap.abs()).clip(0,1))
    mean=span.rolling(N).mean()
    inside=pair((h<=ph)&(l>=pl))
    put('P05',flag(frac<=.1,frac),flag((lower>=2*size)&(upper<=size),frac),
        flag((upper>=2*size)&(lower<=size),frac),flag(np.maximum(upper,lower)>span*.6,frac),
        flag(span>1.5*mean,mean),flag(span==span.rolling(N).min(),mean),
        flag(span==span.rolling(N).max(),mean),flag(((c>ph)&(prev<c.shift(2)))|((c<pl)&(prev>c.shift(2))),c,prev,c.shift(2)),
        flag(l>h.shift(2),c,prev,c.shift(2))-flag(h<l.shift(2),c,prev,c.shift(2)),run(inside))
    sign=np.sign(r)
    def word(v):return windows(np.sign(v)+1,F)@(3.**np.arange(F-1,-1,-1))
    ups=flag(d>0,d)
    downs=flag(d<0,d)
    flat=flag(d==0,d)
    alt=flag(sign*sign.shift()<0,sign,sign.shift())
    persist=flag(sign==sign.shift(),sign,sign.shift())
    u,v,z=[a.rolling(N).mean() for a in (ups,downs,flat)]
    streak=run(ups)+run(downs)+run(flat)
    put('P06',word(d),word(body),word(span.diff()),run(ups),run(downs),run(flat),alt.rolling(N).sum(),
        persist.rolling(N).mean(),u,flag((d<0)&(d.shift()>0),d,d.shift()).rolling(N).mean(),
        entropy(u)+entropy(v)+entropy(z),streak.rolling(N).rank(pct=True))
    rr=r.rolling(N)
    sigma=rr.std(ddof=0)
    ret=rr.sum()
    fast=r.rolling(F).sum()
    eff=div(ret,r.abs().rolling(N).sum())
    put('P07',np.expm1(ret),r.shift(),ret-r,np.expm1(ret)*100,ret.abs(),div(ret,sigma*np.sqrt(N)),
        fast-ret,fast-fast.shift(F),div(pd.Series(windows(r)@(2.**(np.arange(1-N,1)/F))),pd.Series(np.full(len(r),sum(2.**(np.arange(1-N,1)/F))))),
        eff.abs(),eff,div(r,sigma.shift()))
    sma=c.rolling(N).mean()
    e=ema(c,N)
    e2=ema(e,N)
    e3=ema(e2,N)
    def wma(v,n):return pd.Series(windows(v,n)@(np.arange(1,n+1)*2/(n*(n+1))))
    k,kalman,sar=adaptive(c,h,l)
    median=c.rolling(N).median()
    trend=slope(x)
    variance=x.rolling(N).var(ddof=0)
    fitted=trend**2*(N*N-1)/12
    put('P08',sma,e,wma(c,N),2*e-e2,3*e-3*e2+e3,wma(2*wma(c,N//2)-wma(c,N),int(np.sqrt(N))),
        k,median,trend,div(fitted,variance).clip(0,1),np.sqrt((variance-fitted).clip(lower=0)),trend.diff())
    short=ema(c,F)
    med=ema(c,8)
    mac=short-e
    signal=ema(mac,F)
    cross=flag((mac>0)&(mac.shift()<=0),mac,mac.shift())-flag((mac<0)&(mac.shift()>=0),mac,mac.shift())
    order=flag((short>med)&(med>e),short,med,e)-flag((short<med)&(med<e),short,med,e)
    put('P09',c/sma-1,mac,cross,age(cross.abs()),order,pd.concat([short,med,e],axis=1).std(axis=1,skipna=False),
        mac,signal,mac-signal,100*mac/e,run(flag(mac>0,mac))+run(flag(mac<0,mac)))
    tr=np.maximum(h,prev)-np.minimum(l,prev)
    atr=tr.rolling(N).mean()
    up=h-ph
    dn=pl-l
    plus=up.where((up>dn)&(up>0),0).where(up.notna())
    minus=dn.where((dn>up)&(dn>0),0).where(dn.notna())
    pdi,mdi=[100*div(y.rolling(N).mean(),atr) for y in (plus,minus)]
    dx=100*div((pdi-mdi).abs(),pdi+mdi)
    adx=dx.rolling(N).mean()
    def aroon(a):return pd.Series(100*(1-np.argmax(windows(a)[:,::-1],axis=1)/N)).where(mean.notna())
    au,ad=aroon(h),aroon(-l)
    put('P10',plus,minus,pdi,mdi,dx,adx,adx.diff(),au,ad,au-ad,sar,supertrend(c,mid,atr))
    def pos(a,lo,hi):return div(a-lo,hi-lo)
    rsi=100*div(d.clip(lower=0).rolling(N).sum(),d.abs().rolling(N).sum())
    stoch=100*pos(c,l.rolling(N).min(),h.rolling(N).max())
    slow=stoch.rolling(3).mean()
    mad=pd.Series(np.abs(windows(typ)-typ.rolling(N).mean().to_numpy()[:,None]).mean(axis=1))
    pressure=c-np.minimum(l,prev)
    ult=sum(w*div(pressure.rolling(n).sum(),tr.rolling(n).sum()) for w,n in [(4,F),(2,8),(1,N)])
    put('P11',rsi,pos(rsi,rsi.rolling(N).min(),rsi.rolling(N).max()),stoch,slow,slow.rolling(3).mean(),stoch-100,
        div(typ-typ.rolling(N).mean(),.015*mad),2*rsi-100,100*ult/7,
        100*div(ema(ema(d,N),F),ema(ema(d.abs(),N),F)),c-sma.shift(F),np.sign(d.rolling(F).sum())-np.sign(rsi.diff(F)))
    dev=c-sma
    sd=c.rolling(N).std(ddof=0)
    resid=x-x.rolling(N).mean()-trend*(N-1)/2
    phi=div(x.rolling(N).cov(x.shift()),x.shift().rolling(N).var())
    extreme=pos(prev,l.shift().rolling(N).min(),h.shift().rolling(N).max())
    put('P12',dev,div(dev,sd),div(c-median,pd.Series(np.median(abs(windows(c)-median.to_numpy()[:,None]),axis=1))*1.4826),
        rr.rank(pct=True),c-median,resid,div(resid,resid.rolling(N).std()),np.sign(.5-extreme)*r,
        run(flag(dev>0,dev))+run(flag(dev<0,dev)),flag(dev*dev.shift()<0,dev,dev.shift()).rolling(N).sum(),
        -np.log(2)/np.log(phi.where((phi>0)&(phi<1))))
    high=ph.rolling(N).max()
    low=pl.rolling(N).min()
    bw=4*sd/sma
    squeeze=flag(2*sd<1.5*atr,sd,atr)
    put('P13',high,low,(high+low)/2,pos(c,low,high),high-low,c-sma-2*sd,c-sma+2*sd,
        pos(c,sma-2*sd,sma+2*sd),bw,(c-e).abs()-1.5*atr,squeeze,
        flag(squeeze<squeeze.shift(),squeeze,squeeze.shift()))
    bull=flag(c>high,c,high)
    bear=flag(c<low,c,low)
    br=bull-bear
    def carried(y):return y.groupby(br.isna().cumsum()).ffill()
    level=carried(high.where(br==1,low).where(br.abs()==1)).shift()
    direction=carried(br.where(br.abs()==1)).shift()
    test=((l<=level)&(h>=level))
    retest=direction*(c-level)
    put('P14',bull,bear,(c-high).clip(lower=0)+(c-low).clip(upper=0),age(br.abs()),
        flag((br.shift()!=0)&(retest<0),retest,br.shift()),run(br.abs()),retest,
        flag(test&(retest>=0),retest),flag(test&(retest<0),retest),
        flag((c>=low)&(c<=high)&(br.shift()!=0),br.shift(),high,c),br)
    pivot_h=flag(h.shift(2)==h.rolling(5).max(),h.rolling(5).max())
    pivot_l=flag(l.shift(2)==l.rolling(5).min(),l.rolling(5).min())
    def pivot(a,hit):
        y=a.shift(2).where(hit==1)
        return y.groupby(hit.isna().cumsum()).ffill()
    resistance,support=pivot(h,pivot_h),pivot(l,pivot_l)
    ah,al=age(pivot_h),age(pivot_l)
    peak_last=ah<=al
    tol=np.maximum(atr*.1,tick)
    touched_h=flag((h-resistance.shift()).abs()<=tol,resistance.shift(),tol)
    touched_l=flag((l-support.shift()).abs()<=tol,support.shift(),tol)
    put('P15',resistance,support,np.minimum(ah,al),c-resistance.where(peak_last,support),
        resistance-support,(ah-al).abs(),div((resistance-c).where(peak_last,c-support),resistance-support),
        touched_l.rolling(N).sum(),touched_h.rolling(N).sum(),
        flag((h>high)&(c<high),high,c)-flag((l<low)&(c>low),low,c),
        c-(c/(100*tick)).round()*100*tick,
        flag((pivot_h==1)&((resistance-resistance.shift()).abs()<=tol),resistance.shift(),tol),
        flag((pivot_l==1)&((support-support.shift()).abs()<=tol),support.shift(),tol))
    square=r**2
    rv=square.rolling(N).sum()
    hl=np.log(h/l)
    oc=np.log(c/o)
    put('P16',tr,atr,atr/c,safe_mean(span/o),sigma,rv,np.sqrt(rv),r.abs().rolling(N).sum(),
        safe_mean(hl**2)/(4*np.log(2)),safe_mean(.5*hl**2-(2*np.log(2)-1)*oc**2),
        safe_mean(np.log(h/o)*np.log(h/c)+np.log(l/o)*np.log(l/c)),
        np.log(o/prev).rolling(N).var(ddof=0),oc.rolling(N).var(ddof=0))
    ratio=div(r.rolling(F).std(ddof=0),sigma)
    shock=flag(r.abs()>2*sigma.shift(),sigma.shift(),r)
    put('P17',ratio,sigma.rolling(N).rank(pct=True),sigma.rolling(N).std(),
        div(span.rolling(F).mean(),mean),div(mean,span.rolling(F).mean()),run(squeeze),
        shock,age(shock),square.rolling(N).corr(square.shift()),r.abs().rolling(N).corr(r.abs().shift()),
        np.sqrt(rv).diff(),span.rolling(N).corr(span.shift()))
    neg=square.where(r<0,0).where(r.notna()).rolling(N).sum()
    loq,hiq=rr.quantile(.1),rr.quantile(.9)
    bp=np.pi/2*(r.abs()*r.shift().abs()).rolling(N-1).sum()*N/(N-1)
    put('P18',rv-neg,neg,div(rv-neg,neg),rr.skew(),rr.kurt(),loq,hiq,hiq-loq,-loq,
        -pd.Series(np.sort(windows(r),axis=1)[:,:2].mean(axis=1)).where(rv.notna()),shock.rolling(N).sum(),
        r.abs().rolling(N).max(),bp,(rv-bp).clip(lower=0))
    hi_c=c.rolling(N).max()
    lo_c=c.rolling(N).min()
    dd=c/hi_c-1
    rev=flag(sign*sign.shift()<0,sign,sign.shift())
    vr=div(fast.rolling(N).var(),F*rr.var())
    patterns=np.argsort(windows(r,3),axis=1,kind='stable')
    codes=pd.Series(patterns[:,0]*3+patterns[:,1]).where(r.rolling(3).count()==3)
    perm=sum(entropy(flag(codes==k,codes).rolling(N).mean()) for k in (1,2,3,5,6,7))
    w=windows(r)
    walk=(w-w.mean(axis=1)[:,None]).cumsum(axis=1)
    hurst=np.log(div(pd.Series(np.ptp(walk,axis=1)),sigma).where(lambda y:y>0))/np.log(N)
    put('P19',dd,c/lo_c-1,run(flag(dd<0,dd)),N*(1-au/100),N*(1-ad/100),pos(c,lo_c,hi_c),
        d.abs().rolling(N).sum(),rev.rolling(N).sum(),
        100*np.log(div(atr*N,h.rolling(N).max()-l.rolling(N).min()))/np.log(N),
        vr,rr.corr(r.shift()),sign.rolling(N).corr(sign.shift()),perm,hurst)
    # Match the sequential regime definitions, including floating point summation order.
    ranges=span/o
    recent=windows(ranges,3).mean(axis=1)
    prior=windows(ranges,13)[:,:10].mean(axis=1)
    six=windows(r,6)
    strength=pd.Series(abs(six.sum(axis=1))/np.maximum(np.abs(six).sum(axis=1),1e-12))
    valid=ranges.rolling(13).mean()
    vol=flag(pd.Series(recent>1.5*prior),valid)
    trending=flag((vol==0)&(strength>=.6),vol,strength)
    ranging=1-vol-trending
    state=vol+2*trending+3*ranging
    change=flag(state!=state.shift(),state,state.shift())
    freq=sum(flag(state==i,state).rolling(N).mean()*flag(state==i,state) for i in [1,2,3])
    put('P20',vol,trending,ranging,np.sign(r.rolling(6).sum()),np.floor(strength*3).clip(upper=2),
        np.floor(sigma.rolling(N).rank(pct=True)*3).clip(upper=2),run(1-change)+1,
        state.shift()*10+state,change.rolling(N).sum(),age(change),freq,flag(r.abs()>3*sigma.shift(),r,sigma.shift()))
    wc=windows(c)
    fft=np.fft.rfft(wc,axis=1)
    period=N/(1+np.argmax(abs(fft[:,1:]),axis=1))
    fft[:,2:]=0
    residual=c-np.fft.irfft(fft,n=N,axis=1)[:,-1]
    t=np.arange(1-N,1)
    deriv=np.linalg.pinv(np.column_stack([t**0,t,t*t]))[1]
    put('P21',e,median,kalman,c-kalman.shift(),d/np.sqrt(2),wc@deriv,residual,
        pd.Series(period).where(sd>0),flag(np.sign(e.diff())==np.sign(kalman.diff()),e.diff(),kalman.diff()))
    return out.frame()

def safe_mean(x):
    return x.rolling(N).mean()

