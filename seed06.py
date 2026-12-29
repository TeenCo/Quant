"""Round 6 fixed, nonadaptive regime screen. No score-dependent generation."""
import csv, json, itertools, shutil, sys
from pathlib import Path
from datetime import datetime
import numpy as np
from batch_replay import COLUMNS, Engine, Tape, ROOT, Limits, digest
from schedule_bank import ScheduleBank, archive, hashfile, FUSED_DLL, DLL
from screen_tape import REGIMES, FAMILIES, load_series, screening_venue
from screen_context import Series, TICKS
from screen_risk import FEE_RATES

OUT=Path('market_data/seed_06')
LO,HI=1604188800,1638316800
SYMS=('AAPL','EURUSD','BTCUSDT','ETHUSDT')
FRAMES=('15m','30m','1h','4h','1d','1w')
MODES=('neural','frequency','fixed','capped')
STATES={'trending':'momentum','ranging':'reversion','volatile':'expansion'}
RULES=list(itertools.product(range(5),repeat=3))
GRID=ROOT/'grid'
PLAN=dict(window=[LO,HI],state_order=list(STATES),primary=STATES,
          options=['cash','primary','inverse primary','breakout','inverse breakout'],
          rules=RULES,modes=MODES,limits=vars(Limits()),
          screen='Neural only. >=30 trades, positive realized P&L in >=2 of 3 equal UTC time blocks by exit, positive after deleting largest win.',
          distinct='Per cell, first lexicographic ID per exact trade path. Keep all distinct passes. Mark diverse subset in ID order with >=12% signed bar disagreement against each prior subset member, max 32.',
          flags='Unresolved execution or data flags require review. No promotion or validation.',
          blocked='EURUSD_1w',code={})

def save(path,data):
    if path.exists():
        if json.loads(path.read_text())!=json.loads(json.dumps(data)):
            raise ValueError(f'Changed registration {path}')
    else:
        with path.open('x') as f:json.dump(data,f,indent=2,allow_nan=False)

def table(path,rows):
    temp=path.with_suffix('.tmp')
    with temp.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    temp.replace(path)

def cells():
    for i,(frame,symbol) in enumerate(itertools.product(FRAMES,SYMS)):
        yield f'{i:02}_{symbol}_{frame}',symbol,frame

def bank_for(t):
    parts=[]
    for state,primary in STATES.items():
        mask=(t.regimes==REGIMES.index(state))&(t.bars[:,0]==0)
        a,b=[(t.signals[:,FAMILIES.index(f)]*mask).astype(np.int8) for f in (primary,'breakout')]
        parts.append([np.zeros_like(a),a,-a,b,-b])
    return ScheduleBank(np.stack([sum(parts[i][v] for i,v in enumerate(rule)) for rule in RULES]))

def checked(key,s,f):
    t=Tape.load(GRID/key)
    data=Series(s,f,load_series(s,f))
    assert t.meta['inputs']=={s+'_'+f:digest(repr(data.bars).encode())}
    assert t.meta['symbols']==[s] and t.meta['frame']==f
    assert t.meta['rules'][0]['venue']==vars(screening_venue(s))
    assert t.bars[0,14]>=LO and t.bars[-1,16]<=HI
    assert t.terms[0,0]==TICKS[s] and t.terms[0,1]==FEE_RATES[s]
    assert list(t.terms[0,2:6])==[1,2,1,4]
    return t

def register():
    OUT.mkdir(parents=True,exist_ok=True)
    PLAN['code']={str(p):hashfile(p) for p in (Path(__file__),Path('schedule_bank.py'),Path('batch_replay.py'),DLL,FUSED_DLL)}
    inventory=[]
    for key,s,f in cells():
        t=checked(key,s,f)
        eligible=int(np.sum(t.bars[:,0]==0))
        assert (eligible==0)==(s=='EURUSD' and f=='1w')
        bank=bank_for(t)
        inventory.append(dict(cell=key,eligible=eligible,manifest=hashfile(GRID/key/'manifest.json'),
                         bank=digest(memoryview(bank.rows)),bytes=bank.rows.nbytes,
                         distinct_signals=len({x.tobytes() for x in bank.rows}),
                         nonzero=int(np.count_nonzero(bank.rows))))
    reserve=2**30
    assert shutil.disk_usage(OUT).free>reserve>sum(x['bytes'] for x in inventory)*len(MODES)+100_000_000
    save(OUT/'registration.json',dict(plan=PLAN,inventory=inventory,reserved_budget_bytes=reserve))
    print('Registered',len(RULES),'IDs, eligible cells',sum(x['eligible']>0 for x in inventory),
          'distinct signal paths',sum(x['distinct_signals'] for x in inventory if x['eligible']),
          'bank bytes per mode',sum(x['bytes'] for x in inventory),flush=True)

def summarize(rows,label):
    def med(k):
        x=[r[k] for r in rows if np.isfinite(r[k])]
        return float(np.median(x)) if x else None
    return dict(group=label,rows=len(rows),active=int(sum(r['trades']>0 for r in rows)),
                median_net=med('net'),median_sharpe=med('sharpe'),median_drawdown=med('drawdown'),
                median_trades=med('trades'),median_pf=med('pf'),median_cash=med('cash'),
                total_trades=int(sum(r['trades'] for r in rows)),total_cash=int(sum(r['cash'] for r in rows)))

def screen():
    reg=json.loads((OUT/'registration.json').read_text())
    correction=OUT/'reporting_fix.json'
    if correction.exists():
        fix=json.loads(correction.read_text())
        assert fix['registration']==hashfile(OUT/'registration.json')
        assert reg['plan']['code'][__file__]==hashfile(OUT/'registered_seed06.py')
        reg['plan']['code'][__file__]=fix['runner']
    for path,h in reg['plan']['code'].items():
        if hashfile(path)!=h:raise ValueError(path)
    rows=[]
    for (key,s,f),item in zip(cells(),reg['inventory'],strict=True):
        assert key==item['cell'] and hashfile(GRID/key/'manifest.json')==item['manifest']
        if not item['eligible']:continue
        t=Tape.load(GRID/key)
        bank=bank_for(t)
        assert digest(memoryview(bank.rows))==item['bank']
        for mode in MODES:
            target=OUT/key/mode
            archive(GRID/key,bank,target,0,len(RULES),mode=mode,fused=True)
            engine=Engine(t,mode=mode)
            scores=engine.execute(bank.rows)
            stamp=json.loads((target/'0000000000000000.json').read_text())
            assert stamp['full_sha256']==digest(memoryview(scores))
            assert hashfile(target/'0000000000000000.f32')==stamp['sha256']
            signals={};paths={};diverse=[]
            for idx,a in enumerate(bank.rows):
                out,trace=engine.execute(a,True)
                np.testing.assert_array_equal(list(out.values()),scores[idx])
                exits=np.flatnonzero(trace[:,3])
                starts=trace[exits,7].astype(int)
                assert len(exits)==out['trades'] and out['cash']+out['occupied']+len(exits)==len(a)
                path=digest(memoryview(np.column_stack((starts,exits,a[starts],trace[starts,1],trace[starts,2],trace[exits,4],trace[exits,3])).tobytes()))
                pnl=trace[exits,5]
                block=((t.bars[exits,16].astype('i8')-1-LO)*3)//(HI-LO)
                profits=np.bincount(block,weights=pnl,minlength=3)
                assert len(profits)==3 and np.isclose(pnl.sum(),out['net']*10000,atol=1e-8,rtol=0)
                drop=pnl.sum()-pnl.max(initial=0)
                passed=mode=='neural' and len(pnl)>=30 and np.sum(profits>0)>=2 and drop>0
                first=paths.setdefault(path,idx)
                retained=passed and idx==first
                varied=retained and len(diverse)<32 and all(np.count_nonzero(a!=b)*100>=12*len(a) for b in diverse)
                if varied:diverse.append(a)
                rows.append(dict(cell=key,mode=mode,rule=idx,signal_id=signals.setdefault(a.tobytes(),idx),
                                 path_id=first,path_hash=path,block1=profits[0],block2=profits[1],block3=profits[2],
                                 drop_best=drop,passed=int(passed),retained=int(retained),diverse=int(varied),**out))
        print('Verified',key,flush=True)
    table(OUT/'ledger.csv',rows)
    primary=[r for r in rows if r['mode']=='neural']
    kept=[r for r in primary if r['retained']]
    summary=[summarize([r for r in rows if r['mode']==m and r['rule']!=0],m) for m in MODES]
    summary.extend([summarize(kept,'retained'),summarize([r for r in kept if r['diverse']],'diverse')])
    table(OUT/'summary.csv',summary)
    table(OUT/'retained.csv',kept or []) if kept else (OUT/'retained.csv').write_text((OUT/'ledger.csv').read_text().splitlines()[0]+'\n')
    print(json.dumps(dict(total=len(rows),primary=len(primary),paths=sum(r['path_id']==r['rule'] for r in primary),
          passed=sum(r['passed'] for r in primary),summary=summary),indent=2))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Checks required')
    if sys.argv[1:]==['register']:register()
    elif sys.argv[1:]==['screen']:screen()
    else:raise SystemExit('Use register or screen')

