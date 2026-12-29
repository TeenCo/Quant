"""Diagnostic overlay for the frozen Round 3 screen. No new trading decisions."""
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from round03 import ROOT, SYMS, N, prepare, digest
from session_network import forecast, scores

OUT = Path('market_data/round_03_forecasts')
EXE = Path('market_data/forecast_grid.exe')
FIELDS = ['mean_p','win_rate','brier','log_loss','base_brier','base_log_loss']
SIDES = ['long','short']


def sessions(sym):
    a, bars, _ = prepare(sym, 1)
    b, _, _ = prepare(sym, -1)
    np.testing.assert_array_equal(a[:, 2:], b[:, 2:])
    np.testing.assert_array_equal(a[:, 0], b[:, 0])
    for side, data in zip(SIDES, (a,b)):
        if data.tobytes() != (ROOT / f'{sym}_{side}.input').read_bytes():
            raise ValueError('Frozen screen mismatch')
    ok = a[:, 0].astype(bool)
    # First nine votes of each group. The other nine are complements.
    x = a[:, 2:].reshape(-1,5,18)[:,:,:9].reshape(len(a),45)*2-1
    p, base, n = forecast(x, ok, a[:,1], b[:,1])
    use = ok & (n >= 30)
    dates = [datetime.fromtimestamp(t*60, timezone.utc).isoformat() for t in bars[:,0]]
    daily = []
    bins = []
    metrics = []
    for j, data in enumerate((a,b)):
        y = (data[:,1] > 0).astype(float)
        m = scores(p[:,j],base[:,j],y)
        metrics.append(m[use])
        for i in np.flatnonzero(use):
            daily.append([sym,SIDES[j],dates[i],n[i],base[i,j],p[i,2],*m[i]])
        for k in range(10):
            mask = use & ((10*p[:,j]).astype(int)==k)
            if mask.any():
                bins.append([sym,SIDES[j],k/10,(k+1)/10,int(mask.sum()),*m[mask,:2].mean(0)])
    return np.column_stack((a[use,2:],*metrics)), daily, bins


def save(name, header, rows):
    with (OUT/name).open('x',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def run():
    manifest = json.loads((ROOT/'checksums.json').read_text())
    for name in ['review.csv',*[f'{s}_{d}.input' for s in SYMS for d in SIDES]]:
        if digest(ROOT/name)!=manifest[name]:
            raise ValueError(name)
    with (ROOT/'review.csv').open() as f:
        reader=csv.DictReader(f)
        review=list(reader)
        header=reader.fieldnames
    OUT.mkdir(exist_ok=False)
    files=['session_network.py','forecast_screen.py','forecast_grid.rs',EXE,ROOT/'checksums.json','round03.py']
    (OUT/'plan.json').write_text(json.dumps(dict(min_history=30,delay=2,
        hashes={str(p):digest(p) for p in files}),indent=2))
    daily, bins, summary, retained = [], [], [], []
    for sym in SYMS:
        x, rows, cal = sessions(sym)
        daily.extend(rows)
        bins.extend(cal)
        inp=OUT/(sym+'.input')
        x.tofile(inp)
        path=OUT/(sym+'.bin')
        subprocess.run([EXE,inp,path],check=True)
        grid=np.memmap(path,dtype='<f4',mode='r',shape=(N,13))
        assert path.stat().st_size==N*13*4
        valid=grid[:,0]>0
        assert np.isfinite(grid[valid]).all()
        print(sym,valid.sum(),'paired IDs scored',flush=True)
        for j,side in enumerate(SIDES):
            avg=x[:,90+6*j:96+6*j].mean(0)
            summary.append([sym,side,len(x),*avg])
            print(side,len(x),avg.round(6),flush=True)
        def verify(rule):
            ix=18*np.arange(5)+rule//18**np.arange(5)%18
            mask=x[:,ix].sum(axis=1)>=3
            assert grid[rule,0]==mask.sum()
            if mask.any():
                np.testing.assert_allclose(grid[rule,1:],x[mask,90:].mean(0),atol=1e-7)
        for rule in np.linspace(0,N-1,64,dtype=int):
            verify(rule)
        for row in review:
            if row['screen'].startswith(sym+'_'):
                rule=int(float(row['id']))
                verify(rule)
                j=SIDES.index(row['screen'].split('_')[1])
                retained.append([*row.values(),int(grid[rule,0]),*grid[rule,1+6*j:7+6*j]])
    assert len(retained)==len(review)
    save('review.csv',header+['scored_trades',*FIELDS],retained)
    save('daily.csv',['symbol','side','open_utc','history','base_p','p_neither',*FIELDS],daily)
    save('calibration.csv',['symbol','side','lower','upper','count','mean_p','win_rate'],bins)
    save('summary.csv',['symbol','side','sessions',*FIELDS],summary)
    (OUT/'checksums.json').write_text(json.dumps({f.name:digest(f) for f in OUT.iterdir()},indent=2))


if __name__=='__main__':
    run()
