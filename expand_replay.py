"""Recover an audited candidate by its fixed ID without performance-based selection."""
from pathlib import Path
import json
import numpy as np
from schedule_bank import recover,ScheduleBank
from batch_replay import Tape,DECISIONS,REASONS,KEYS


def expand(tape_dir,folder,index,output):
    summary,trace=recover(tape_dir,folder,index)
    tape=Tape.load(tape_dir)
    folder=Path(folder)
    job=json.loads((folder/'job.json').read_text())
    bank=ScheduleBank(np.memmap(folder/'bank.i8',mode='r',dtype='i1',shape=tuple(job['shape'])),job['votes'])
    signals=bank.actions(index,1)[0]
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    (output/'summary.json').write_text(json.dumps({k:float(v) if np.isfinite(v) else None
                                                   for k,v in summary.items()},indent=2))
    def distribution(f):
        return dict(zip(KEYS,f[:13]),probabilities=f[13:28].tolist(),conditional_bps=f[28:].tolist())
    with (output/'events.jsonl').open('x') as file:
        for j,s,opening,day,*_ in tape.events:
            i=int(j)
            bar=tape.bars[i]
            event=dict(bar=i,symbol=tape.meta['symbols'][int(s)])
            if opening:
                side=int(signals[i])
                status=DECISIONS[int(trace[i,0])]
                event.update(open=int(bar[14]),status=status,side=side)
                if side and status not in ('occupied','no_open','history_quality'):
                    neural,base=tape.forecasts[i,int(side==1)]
                    event.update(neural=distribution(neural),frequency=distribution(base))
                if status=='entered':
                    event.update(units=trace[i,1],entry=trace[i,2])
            else:
                event.update(close=int(bar[16]))
                if day>=0:event.update(equity=trace[i,6])
                if trace[i,3]:
                    event.update(reason=REASONS[int(trace[i,3])],exit=trace[i,4],pnl=trace[i,5],
                                 entry_bar=int(trace[i,7]))
            file.write(json.dumps(event,allow_nan=False)+'\n')
    return summary


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('tape',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('index',type=int)
    parser.add_argument('output',type=Path)
    a=parser.parse_args()
    expand(a.tape,a.folder,a.index,a.output)
