"""Compare single and dual worker kernels on the same eligible synthetic inputs."""
import csv,hashlib
from time import perf_counter, strftime
import numpy as np
from schedule_bank import ROOT, Engine, ScheduleBank, Tape, digest, fused_scores


def main():
    grid = ROOT / 'grid'
    report = ROOT / strftime('workers_%Y%m%d_%H%M%S.csv')
    totals = {1: 0., 2: 0.}
    count = 65536
    cells = 0
    with (grid / 'timing.csv').open() as source, report.open('x', newline='') as fp:
        writer = csv.writer(fp)
        writer.writerow(['cell', 'rows', 'workers', 'seconds', 'per_second', 'full_sha256'])
        for i, row in enumerate(csv.DictReader(source)):
            if (row['symbol'],row['frame']) == ('EURUSD','1w'):
                continue
            key = f"{i:02}_{row['symbol']}_{row['frame']}"
            tape = Tape.load(grid / key)
            data = np.random.default_rng(692).integers(-1, 2, (256,len(tape.bars)), dtype=np.int8)
            bank = ScheduleBank(data, 5)
            previous = None
            for workers in ((1,2) if i%2 else (2,1)):
                engine = Engine(tape, workers=workers)
                start = perf_counter()
                scores = fused_scores(engine, bank, 0, count)
                elapsed = perf_counter() - start
                checksum = digest(memoryview(scores))
                del scores
                if previous is not None and checksum != previous:
                    raise ValueError(f'Worker mismatch at {key}')
                previous = checksum
                totals[workers] += elapsed
                writer.writerow([key,count,workers,elapsed,count/elapsed,checksum])
                fp.flush()
            cells += 1
    print(report, {w: round(cells*count/t) for w,t in totals.items()})


def light_cells():
    """Follow up on the six cells above 1M/s in the initial loaded v6 run."""
    report=ROOT/strftime('light_%Y%m%d_%H%M%S.csv')
    with report.open('x',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['cell','rows','loaded_seconds','per_second','total_trades','active_rows','full_sha256'])
        for key in ('00_AAPL_15m','09_EURUSD_1h','13_EURUSD_4h','17_EURUSD_1d','22_BTCUSDT_1w','23_ETHUSDT_1w'):
            tape=Tape.load(ROOT/'grid'/key)
            data=np.random.default_rng(692).integers(-1,2,(256,len(tape.bars)),dtype=np.int8)
            bank=ScheduleBank(data,5)
            engine=Engine(tape)
            seconds=trades=active=0
            checksum=hashlib.sha256()
            for i in range(0,1_000_000,65536):
                start=perf_counter()
                scores=fused_scores(engine,bank,i,min(65536,1_000_000-i))
                seconds+=perf_counter()-start
                trades+=int(scores[:,3].sum())
                active+=int(np.count_nonzero(scores[:,3]))
                checksum.update(memoryview(scores))
            writer.writerow([key,1_000_000,seconds,1_000_000/seconds,trades,active,checksum.hexdigest()])
    print(report)


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--light',action='store_true')
    light_cells() if parser.parse_args().light else main()
