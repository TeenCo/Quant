"""Bounded public archive retrieval for the development-window reconciliation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import subprocess,lzma
from prepare07 import HOME,checked,np,sha,LO,HI
from reduce07 import table

OUT=HOME/'reconcile'
DAYS='2020-11-30 2020-12-21 2020-12-25 2021-02-11 2021-03-06 2021-04-20 2021-04-25 2021-08-13 2021-09-29'.split()

def hours():
    bars=checked('EURUSD','1d')
    h=set()
    for r in bars.itertuples():
        if not r.available:h.add(r.start//60)
        if r.missing_close:h.add((r.end-1)//60)
    start=bars.start.to_numpy()*60000
    end=bars.end.to_numpy()*60000
    for p in sorted((HOME/'raw'/'EURUSD').glob('*.npy')):
        ms=np.load(p,mmap_mode='r')['ms']
        for k in np.flatnonzero(np.diff(ms)>300000):
            a,b=int(ms[k]),int(ms[k+1])
            i=np.searchsorted(start,a,side='right')-1
            if i>=0 and b<end[i]:h.update(range(a//3600000,b//3600000+1))
    for i in np.flatnonzero(bars.gap):
        h.update(range(int(bars.end.iloc[i-1])//60,int(bars.start.iloc[i])//60))
    return sorted(h)

def fetch(job):
    url,name=job
    path=OUT/name
    tmp=OUT/(name+'.part')
    status='cached'
    if not path.exists():
        r=subprocess.run(['curl.exe','-fsSL','--max-time','35','--max-filesize','70000000',url,'-o',str(tmp)],capture_output=True)
        status=str(r.returncode)
        if r.returncode==0:
            try:
                if name.endswith('.bi5') and tmp.stat().st_size:
                    width=24 if '-' in name else 20
                    if len(lzma.decompress(tmp.read_bytes()))%width:raise ValueError()
                elif name.endswith('.zip') and tmp.read_bytes()[:2]!=b'PK':raise ValueError()
                tmp.replace(path)
            except (ValueError,lzma.LZMAError):status='invalid'
    return dict(name=name,url=url,status=status,bytes=path.stat().st_size if path.exists() else -1,
                sha256=sha(path) if path.exists() else '')

def main():
    OUT.mkdir(exist_ok=True)
    jobs=[]
    for day in DAYS:
        for s in ('BTCUSDT','ETHUSDT'):
            name=f'{s}-aggTrades-{day}.zip'
            for ext in ('.CHECKSUM',''):
                jobs.append((f'https://data.binance.vision/data/spot/daily/aggTrades/{s}/{name}{ext}',name+ext))
    for hour in hours():
        assert LO<=hour*3600<HI
        d=datetime.fromtimestamp(hour*3600,timezone.utc)
        jobs.append((f'https://datafeed.dukascopy.com/datafeed/EURUSD/{d.year}/{d.month-1:02}/{d.day:02}/{d.hour:02}h_ticks.bi5',f'{hour}.bi5'))
    print('requests',len(jobs),flush=True)
    with ThreadPoolExecutor(5) as pool:
        rows=[]
        for r in pool.map(fetch,jobs):
            rows.append(r)
            if len(rows)%10==0:print(len(rows),sum(x['bytes']>0 for x in rows),flush=True)
    table(OUT/'sources.csv',rows)
    print('files',sum(x['bytes']>0 for x in rows))

    raw=[]
    for day in ['2020-12-21','2021-02-11','2021-04-25','2021-08-13']:
        for s in ('BTCUSDT','ETHUSDT'):
            name=f'{s}-trades-{day}.zip'
            for ext in ('.CHECKSUM',''):
                raw.append((f'https://data.binance.vision/data/spot/daily/trades/{s}/{name}{ext}',name+ext))
    alt=[]
    minutes={}
    for url,name in jobs:
        if not name.endswith('.bi5'):continue
        if not (OUT/name).exists():
            alt.append((url.replace('datafeed.dukascopy.com','www.dukascopy.com'),name))
        date=datetime.fromtimestamp(int(name.split('.')[0])*3600,timezone.utc).date()
        for side in ['BID','ASK']:
            file=f'{date}-{side}.bi5'
            minutes[file]=(url.rsplit('/',1)[0]+f'/{side}_candles_min_1.bi5',file)
    def fallback(job):
        result=fetch(job)
        if result['bytes']<0:
            result=fetch((job[0].replace('datafeed.dukascopy.com','www.dukascopy.com'),job[1]))
        return result
    with ThreadPoolExecutor(4) as pool:
        for file,tasks,fn in [('raw_sources.csv',raw,fetch),('fx_alt.csv',alt,fetch),
                              ('fx_minutes.csv',list(minutes.values()),fallback)]:
            if tasks:
                target=OUT/file
                if target.exists():target=OUT/('retry_'+file)
                table(target,list(pool.map(fn,tasks)))

if __name__=='__main__':main()
