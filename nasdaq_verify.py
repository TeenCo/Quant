"""Reconcile summaries and expose the local monthly panel without copying it."""
from nasdaq_fetch import ROOT, MONTHS
from history_frames import duckdb
import json

def verify():
    root=ROOT.resolve().as_posix().replace("'","''")
    db=duckdb.connect(str(ROOT/'markets.duckdb'),config={'threads':2})
    db.execute(f"""create or replace view candidates as
        select * from read_csv_auto('{root}/coverage.csv',sample_size=-1,types={{'ticker':'VARCHAR'}})""")
    db.execute(f"""create or replace view stock_minutes as
        select * from read_parquet('{root}/regular/20*.parquet')""")
    db.execute("""create or replace view candidate_minutes as
        select * from stock_minutes semi join candidates using(ticker)""")
    db.execute(f"""create or replace view spx_minutes as
        select * from read_parquet('{root}/SPX/*/1m.parquet')""")
    stats=json.loads((ROOT/'status.json').read_text())
    assert len(MONTHS)==stats['months']==60
    for m in MONTHS:
        n=db.execute("select count(*) from read_parquet(?)",[f'{root}/regular/{m}.parquet']).fetchone()[0]
        rows,total=db.execute("""select sum(r.minutes),sum(r.minutes) filter(where c.ticker is not null)
                    from read_csv_auto(?,types={'ticker':'VARCHAR'}) r left join candidates c using(ticker)""",
                    [f'{root}/regular/{m}.csv']).fetchone()
        assert n==rows and total==db.execute(f'select sum("{m}") from candidates').fetchone()[0],m
    assert db.execute('select count(*) from spx_minutes').fetchone()[0]==487922
    print(db.execute("select ticker,months,minutes from candidates where ticker in ('MSFT','AAPL','NVDA','TSLA','AMZN')").fetchall())
    print(db.execute("select count(*),sum(minutes) from candidates").fetchone())
    print(db.execute("select count(*) from stock_minutes").fetchone())
    db.close()

if __name__=='__main__':
    verify()
