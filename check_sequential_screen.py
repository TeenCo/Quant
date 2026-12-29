"""Read-only input checks plus one bounded plumbing check. No parameter sweep."""
import json
from pathlib import Path
from collections import Counter
from screen_context import SYMBOLS, FRAMES, Series, load_series, context
from sequential_screen import run

OUT=Path('market_data/pre_seed_06/engine_check')
PLAN=dict(frame='1h',start='2021-08-01',until='2021-08-15',mode='neural',rules=[
    dict(symbol='BTCUSDT',family='momentum',higher='4h',venue=dict(min_order=0,step=0)),
    dict(symbol='ETHUSDT',family='spread',peer='BTCUSDT',venue=dict(min_order=0,step=0))])


def check():
    OUT.mkdir(parents=True,exist_ok=True)
    records=[]
    for symbol in SYMBOLS:
        for frame in FRAMES:
            s=Series(symbol,frame,load_series(symbol,frame))
            clean=sum(not any(s.issues[i-14:i-1]) and s.bars[i].available for i in range(14,len(s.bars)))
            r=dict(symbol=symbol,frame=frame,bars=len(s.bars),clean_origins=clean,
                   flags=dict(Counter(f for flags in s.issues for f in flags)))
            records.append(r)
            print(symbol,frame,len(s.bars),clean,flush=True)
    (OUT/'coverage.json').write_text(json.dumps(records,indent=2))
    n=1
    while (OUT/f'check_{n}').exists():
        n+=1
    result=run(PLAN,OUT/f'check_{n}')
    print('Replay',n,result['trades'],result['scored'],result['decisions'],flush=True)


if __name__=='__main__':
    check()
