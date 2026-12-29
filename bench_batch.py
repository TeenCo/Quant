"""Bounded synthetic load test. Signed inputs are generated without looking at prices or returns."""
import sys,json,time,shutil
import numpy as np
from schedule_bank import ROOT,Tape,ScheduleBank,archive,recover

def bench(output):
    output.mkdir(exist_ok=False)
    report=[]
    for name,n in [('daily',200000),('hourly',8000),('portfolio',2500)]:
        path=ROOT/name
        tape=Tape.load(path)
        # Reproducible engineering fixture only. Never propose or evaluate an alpha family.
        rng=np.random.default_rng(692)
        matrix=rng.integers(-1,2,(256,len(tape.bars)),dtype=np.int8)
        bank=ScheduleBank(matrix,5)
        for threads in [1,2,2]:
            target=output/f'{name}_{threads}_{len(report)}'
            t=time.perf_counter()
            archive(path,bank,target,0,n,workers=threads,compact=True)
            elapsed=time.perf_counter()-t
            for i in (0,n//2,n-1):recover(path,target,i)
            item=dict(tape=name,workers=threads,seconds=elapsed,rows=n,per_second=n/elapsed,
                      bytes=sum(f.stat().st_size for f in target.iterdir()))
            print(item,flush=True)
            report.append(item)
            (output/'timing.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':bench(ROOT/sys.argv[1])
