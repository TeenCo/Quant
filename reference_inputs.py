"""Private reference inputs only. No minute screening outputs."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
import subprocess
from history_frames import utc
OUT=Path('market_data/pre_seed_06/repair')
LO,HI=utc(date(2020,11,1)),utc(date(2021,12,1))
MONTHS=[f'{i//12}-{i%12+1:02}' for i in range(2020*12+10,2021*12+11)]


def fetch(pair):
    url,dest=pair
    if dest.exists():return
    temp=dest.with_suffix(dest.suffix+'.tmp')
    r=subprocess.run(['curl.exe','-fsSL','--max-filesize','2000000','--max-time','15','--retry','1',url,'-o',str(temp)],capture_output=True)
    if r.returncode:
        raise RuntimeError(str(dest))
    temp.replace(dest)


if __name__=='__main__':
    jobs=[]
    for s in ('BTCUSDT','ETHUSDT'):
        for m in MONTHS:
            name=f'{s}-15m-{m}.zip'
            for ext in ('.CHECKSUM',''):
                jobs.append((f'https://data.binance.vision/data/spot/monthly/klines/{s}/15m/{name}{ext}',OUT/(name+ext)))
    jobs.append(('https://query1.finance.yahoo.com/v8/finance/chart/AAPL?period1=1604188800&period2=1638316800&interval=1d',OUT/'daily.json'))
    print('jobs',len(jobs),flush=True)
    with ThreadPoolExecutor(5) as pool:
        for i,_ in enumerate(pool.map(fetch,jobs)):
            if (i+1)%100==0:print('checked',i+1,flush=True)
