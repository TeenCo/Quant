"""Verify regular-session minute coverage, preserving every raw listing for later reclassification."""
from nasdaq_fetch import ROOT, MONTHS
from history_frames import duckdb, pd, sessions, utc, START, END
import time, sys

def audit(wait=False):
    db=duckdb.connect(config={'threads':1,'memory_limit':'550MB'})
    db.execute("set preserve_insertion_order=false")
    db.execute("set temp_directory='market_data/composite/temp'")
    calendar=pd.DataFrame([(a//1440,a,a+n) for a,n,_ in sessions('AAPL')
                           if utc(START)<=a<utc(END)],columns=['day_id','a','b'])
    db.execute('create temp table hours as select * from calendar')
    out=ROOT/'regular'
    out.mkdir(exist_ok=True)
    while True:
        missing=[]
        for month in MONTHS:
            path=ROOT/(month+'.parquet')
            counts=out/(month+'.csv')
            if counts.exists():
                continue
            if not path.exists():
                missing.append(month)
                continue
            print('Reading',month,flush=True)
            tmp=out/(month+'.tmp')
            import numpy as np
            final=tmp.with_suffix('.parquet')
            if final.exists():
                save_counts(db,final,tmp,counts)
                continue
            db.read_parquet(str(path)).create_view('raw',replace=True)
            db.execute("""create or replace temp view regular as
              with r as (select ticker, (epoch_us(timestamp::timestamptz)//60000000)::integer t,
                         open,high,low,close,volume
                         from raw where epoch_us(timestamp::timestamptz)%60000000=0)
              select r.* from r join hours on t//1440=day_id and t>=a and t<b""")
            keys=db.execute("select hash(ticker,t) k from regular").fetchnumpy()['k']
            keys.sort()
            repeated=pd.DataFrame({'k':np.unique(keys[1:][keys[1:]==keys[:-1]])})
            del keys
            db.execute("""create or replace temp table duplicates as
                select ticker,t from regular semi join repeated on hash(ticker,t)=k
                group by ticker,t having count(*)>1""")
            db.execute("""copy (
              select ticker,t as start_minute, t+1 as end_minute,open,high,low,close,volume
              from regular anti join duplicates using(ticker,t) where low>0 and high>=greatest(open,close)
                and low<=least(open,close) and isfinite(open) and isfinite(close)
                and isfinite(high) and isfinite(low) and isfinite(volume) and volume>=0
              ) to ? (format parquet,compression snappy,row_group_size 8192)""",
              [str(tmp)])
            tmp.replace(final)
            save_counts(db,final,tmp,counts)
            print(month,'ready',flush=True)
        if not missing or not wait:
            break
        time.sleep(30)

def save_counts(db,final,tmp,counts):
    db.execute("""copy (select ticker,count(*) as "minutes",min(start_minute) as first_minute,
                    max(start_minute) as last_minute from read_parquet(?) group by ticker
                    order by ticker) to ? (format csv,header)""",[str(final),str(tmp)])
    tmp.replace(counts)

if __name__=='__main__':
    audit('--wait' in sys.argv)
