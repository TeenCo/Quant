"""Private index data. Keep daily checks independent of minute observations."""
from nasdaq_fetch import ROOT
import history_frames as hf
import json

def daily(symbol):
    a=json.loads((ROOT/f'{symbol}_daily.json').read_text())['chart']['result'][0]
    assert a['meta']['symbol']=='^'+symbol
    d=hf.pd.DataFrame(a['indicators']['quote'][0])
    d['day']=hf.pd.to_datetime(a['timestamp'],unit='s',utc=True).date
    assert d.day.is_unique and d.close.notna().all()
    d.to_csv(ROOT/f'{symbol}_daily.csv',index=False)
    return d.set_index('day').close

def build():
    check=daily('GSPC')
    assert daily('IXIC').index.equals(check.index)
    df=hf.pd.read_csv(ROOT/'SPX_CT.txt',parse_dates=['datetime'])
    df=df[df.datetime.dt.date.isin(check.index)].copy()
    df['t']=df.datetime.dt.tz_localize('America/Chicago').astype('datetime64[ns, UTC]').astype('int64')//60000000000
    df=df[~df.t.duplicated(keep=False)]
    db=hf.duckdb.connect()
    target=ROOT/'minutes'/'SPX'
    target.mkdir(parents=True,exist_ok=True)
    df['month']=df.datetime.dt.strftime('%Y-%m')
    for m,part in df.groupby('month'):
        db.execute("""copy (select t,open,high,low,close,null::double volume,
                   'thillsss/SPX' as source from part) to ? (format parquet)""",[str(target/(m+'.parquet'))])
    original=hf.sessions
    hf.sessions=lambda symbol:original('AAPL')
    hf.ROOT=ROOT
    hf.FRAMES={'1m':1,'5m':5,**hf.FRAMES}
    hf.build('SPX')
    bars=db.execute("select start_minute,close from read_parquet(?) order by 1",
                    [str(ROOT/'SPX/*/1d.parquet')]).df()
    bars.index=hf.pd.to_datetime(bars.start_minute,unit='m',utc=True).dt.date
    diff=(bars.close/check-1)*10000
    diff.to_csv(ROOT/'SPX'/'close_difference_bp.csv')
    print(diff.abs().describe())

if __name__=='__main__':
    build()
