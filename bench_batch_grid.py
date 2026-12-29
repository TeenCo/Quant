"""Validate the full 24-cell grid against the previous fixed readiness benchmark."""
import csv,json,time
import numpy as np
from screen_tape import compile_tape,Series,Rule,screening_venue,load_series
from batch_replay import verify,Tape,ROOT
from schedule_bank import ScheduleBank,archive,recover

def check_grid():
    old=ROOT.parent/'timing_a'
    root=ROOT/'grid'
    root.mkdir(exist_ok=True)
    with (old/'timing.csv').open() as fp:
        jobs=list(csv.DictReader(fp))[:24]
    with (root/'timing.csv').open('w',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['symbol','frame','reference_seconds','tape_seconds','bars','signals',
                         'trades','marks','synthetic_count','batch_seconds','per_second'])
        for row in jobs:
            s,f=row['symbol'],row['frame']
            key=f"{int(row['job']):02}_{s}_{f}"
            path=root/key
            t0=time.perf_counter()
            if path.exists():
                t=Tape.load(path)
            else:
                data=Series(s,f,load_series(s,f))
                t=compile_tape({s:data},[Rule(s,'momentum',screening_venue(s))])
                t.save(path)
            build=time.perf_counter()-t0
            ref={k:json.loads((old/key/(k+'.json')).read_text()) for k in ('summary','signals','equity','trades')}
            verify(t,ref,t.actions({s:('momentum','any')}))
            bank=ScheduleBank(np.random.default_rng(692).integers(-1,2,(256,len(t.bars)),dtype=np.int8),5)
            n=max(1024,min(50000,24000000//len(t.bars)))
            target=root/(key+'_synthetic')
            if target.exists():raise ValueError('Refusing to time cached results')
            begin=time.perf_counter()
            archive(path,bank,target,0,n,compact=True)
            sec=time.perf_counter()-begin
            recover(path,target,n-1)
            writer.writerow([s,f,row['seconds'],build,len(t.bars),len(ref['signals']),len(ref['trades']),
                             len(ref['equity']),n,sec,n/sec])
            fp.flush()
            print(key,round(build,2),round(n/sec),flush=True)

if __name__=='__main__':check_grid()
