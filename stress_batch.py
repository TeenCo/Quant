"""Longer synthetic performance check, restart verification and full-record shard audit."""
from pathlib import Path
import numpy as np
from schedule_bank import ROOT,ScheduleBank,archive,recover,Tape,Engine,hashfile
from time import perf_counter
import hashlib,json,sys


def check(dest):
    dest.mkdir(exist_ok=False)
    report=[]
    for name,n in [('daily',1_000_000),('hourly',65536),('portfolio',16384)]:
        path=ROOT/name
        tape=Tape.load(path)
        # Predetermined synthetic decisions for load testing only, independent of bars and neural outputs.
        matrix=np.random.default_rng(692).integers(-1,2,(256,len(tape.bars)),dtype=np.int8)
        bank=ScheduleBank(matrix,5)
        target=dest/name
        args=(path,bank,target,0,n)
        t=perf_counter()
        archive(*args,compact=True)
        elapsed=perf_counter()-t
        t=perf_counter()
        archive(*args,compact=True)
        resumed=perf_counter()-t
        stat=json.loads((target/'0000000000000000.json').read_text())
        full=hashlib.sha256()
        engine=Engine(tape,workers=1)
        for i in range(0,stat['rows'],256):
            data=engine.execute(bank.actions(i,min(256,stat['rows']-i)))
            full.update(memoryview(data))
        assert full.hexdigest()==stat['full_sha256']
        for i in [0,n//2,n-1]:
            recover(path,target,i)
        item=dict(tape=name,workers=2,seconds=elapsed,rows=n,per_second=n/elapsed,resume_seconds=resumed,
                  single_thread_equal_rows=stat['rows'],bytes=sum(p.stat().st_size for p in target.iterdir()))
        print(item,flush=True)
        report.append(item)
        (dest/'timing.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__':check(ROOT/sys.argv[1])
