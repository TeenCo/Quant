"""Fixed work benchmark including load, event replay, hashes and output serialization."""
from pathlib import Path
import json,time,sys,csv,shutil
from sequential_screen import run
from screen_context import SYMBOLS,FRAMES,load_series,Series
from screen_risk import screening_venue
from datetime import datetime,timezone

ROOT=Path('market_data/pre_seed_06')
def check(output):
    output.mkdir(exist_ok=False)
    jobs=[(s,f) for f in FRAMES for s in SYMBOLS]
    # Replicates are timing checks. Never count them as new strategies.
    jobs += [('BTCUSDT','1h')]*2+[('portfolio','1h')]*3
    (output/'workload.json').write_text(json.dumps(dict(jobs=jobs,created=datetime.now(timezone.utc).isoformat(),
        family='momentum',mode='neural',timing='serial end-to-end including I/O',free=shutil.disk_usage(ROOT).free)))
    with (output/'timing.csv').open('x',newline='') as fp:
        w=csv.writer(fp)
        w.writerow('job symbol frame bars origins seconds bytes trades short_blocked size_blocked exit_flags suspect net sharpe dd pf rr cash'.split())
        for j,(s,f) in enumerate(jobs):
            syms=SYMBOLS if s=='portfolio' else [s]
            plan=dict(frame=f,mode='neural',rules=[dict(symbol=sym,family='momentum',venue='screen') for sym in syms])
            folder=output/f'{j:02}_{s}_{f}'
            start=time.perf_counter()
            result=run(plan,folder)
            duration=time.perf_counter()-start
            size=sum(p.stat().st_size for p in folder.iterdir())
            origins=bars=0
            for symbol in syms:
                data=Series(symbol,f,load_series(symbol,f))
                bars+=len(data.bars)
                origins+=sum(not any(data.issues[i-14:i-1]) and data.bars[i].available for i in range(14,len(data.bars)))
            trades=json.loads((folder/'trades.json').read_text())
            for t in trades:
                venue=screening_venue(t['symbol'])
                assert venue.allowed(t['units'],t['entry'],t['start'])
                assert not (venue.long_only and t['side']<0)
                assert t['exit_size_ok']==venue.allowed(t['units'],t['exit'],t['end']-1)
            assert len(trades)==result['trades']
            d=result['decisions']
            w.writerow([j,s,f,bars,origins,duration,size,len(trades),d.get('short_unavailable',0),
                        d.get('order_minimum',0),result['exit_size_failures'],result['suspect_trades'],
                        *[result[k] for k in ('net','sharpe','drawdown','pf','rr','cash')]])
            fp.flush()
            print(j,s,f,origins,round(duration,3),len(trades),flush=True)

if __name__=='__main__':
    check(ROOT/sys.argv[1])
