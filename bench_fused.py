"""Bounded synthetic replay against existing private benchmark checksums."""
import csv,json,time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from schedule_bank import ROOT,ScheduleBank,archive,recover

def main(steady=False,rows=None,workers=2):
    uniform=steady or rows is not None
    if rows is not None and not 1<=rows<=65536:
        raise ValueError('Use one bounded shard per cell')
    grid=ROOT/'grid'
    dest=ROOT/time.strftime('fused_%Y%m%d_%H%M%S.csv')
    total=0.
    with (grid/'timing.csv').open() as source,dest.open('x',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['cell','count','seconds','per_second','full_sha256'])
        for i,row in enumerate(csv.DictReader(source)):
            key=f"{i:02}_{row['symbol']}_{row['frame']}"
            if uniform and key.endswith('EURUSD_1w'):
                continue
            old=grid/(key+'_synthetic')
            n=rows or (16384 if steady else int(row['synthetic_count']))
            bank=ScheduleBank(np.random.default_rng(692).integers(-1,2,(256,int(row['bars'])),dtype=np.int8),5)
            with TemporaryDirectory(dir=ROOT) as folder:
                start=time.perf_counter()
                archive(grid/key,bank,folder,0,n,compact=True,fused=True,workers=workers)
                sec=time.perf_counter()-start
                stamp='0000000000000000.json'
                before=json.loads((old/stamp).read_text())
                after=json.loads((Path(folder)/stamp).read_text())
                if not uniform and before!=after:
                    raise ValueError(f'Checksum mismatch for {key}: {before} {after}')
                recover(grid/key,folder,n-1)
                total+=sec/n
                writer.writerow([key,n,sec,n/sec,after['full_sha256']])
                fp.flush()
                print(key,round(n/sec),flush=True)
    print(dest, 'equal mix/sec', (23 if uniform else 24)/total)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--steady',action='store_true',help='16,384 schedules per eligible cell')
    parser.add_argument('--rows',type=int)
    parser.add_argument('--workers',type=int,default=2)
    main(**vars(parser.parse_args()))
