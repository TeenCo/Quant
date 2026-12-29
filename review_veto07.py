"""Read-only input review of passive windows. No schedule generation or trades."""
from collections import Counter
import json
from pathlib import Path
import numpy as np
from interruptions07 import checked,spot_dir,pd,OUT,plan
from reconciled07 import tape,sha,dump,table
from round07_driver import RUN,SEAL,build_id

DEST = OUT/'veto_review'


def classify(b,flags,i):
    # The last tape end on each UTC date supplies that day's equity mark.
    days = (b.end.to_numpy()-1)//1440
    last = np.r_[days[:-1]!=days[1:],True]
    held = np.arange(len(b))>=i
    fills = np.isin(np.arange(len(b)),[i,len(b)-1])
    daily = held & last
    missing = daily & b.missing_close.to_numpy(bool)
    assert not (missing & ~flags).any()
    assert b.available.iloc[i] and not b.missing_close.iloc[-1]
    return dict(held=held,fill=fills,mark=daily,missing=missing)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert SEAL.read_text().strip()==build_id()
    path = OUT.parent/'run_v1'/'manifest.json'
    assert sha(path)==RUN
    run = json.loads(path.read_text())
    for name,h in run['inputs'].items():
        assert sha(name)==h
    assert sha(OUT/'attribution.json')==json.loads((OUT/'dependence'/'report.json').read_text())['attribution']
    for name,h in json.loads((OUT/'attribution.json').read_text())['hashes'].items():
        assert sha(OUT/name)==h
    causes = pd.read_csv(OUT/'bar_causes.csv')
    cells,events = [],[]
    for key,s,f in run['cells']:
        t = tape(key,s,f)
        b = checked(s,f) if s in ('AAPL','EURUSD') else pd.read_csv(spot_dir(s,f)/'bars.csv')
        np.testing.assert_array_equal(b.start*60,t.bars[:,14])
        np.testing.assert_array_equal(b.end*60,t.bars[:,16])
        np.testing.assert_allclose(b.c,t.bars[:,6],rtol=1e-12,atol=0)
        flags = t.bars[:,2].astype(bool)
        issues = causes[causes.key==key]
        np.testing.assert_array_equal(issues['index'],np.flatnonzero(flags))
        i = int(np.flatnonzero(t.bars[:,0]==0)[0])
        masks = classify(b,flags,i)
        counts = {k:int((v&flags).sum()) for k,v in masks.items()}
        for event in issues.itertuples(index=False):
            j = event.index
            if j<i:
                continue
            assert event.start==b.start.iloc[j] and event.end==b.end.iloc[j]
            events.append(dict(key=key,index=j,end_minute=event.end,causes=event.causes,
                               **{k:int(v[j]) for k,v in masks.items()}))
        group = ('missing_close' if counts['missing'] else 'flagged_mark' if counts['mark']
                 else 'interior_only' if counts['held'] else 'clear')
        cells.append(dict(key=key,first=i,final=len(b)-1,mark_count=int(masks['mark'].sum()),
                          group=group,**counts))
    assert len(cells)==23 and not any(c['fill'] for c in cells)
    summary = dict(run=RUN,driver=build_id(),script=sha(Path(__file__)),
                   groups=Counter(c['group'] for c in cells),
                   totals={k:sum(c[k] for c in cells) for k in ('held','fill','mark','missing')},
                   missing_dates=len({(e['end_minute']-1)//1440 for e in events if e['missing']}))
    DEST.mkdir(exist_ok=True)
    table(DEST/'cells.csv',cells)
    table(DEST/'events.csv',events)
    summary['hashes'] = {name:sha(DEST/name) for name in ('cells.csv','events.csv')}
    dump(DEST/'report.json',summary)
    print(summary)


if __name__=='__main__':
    main()
