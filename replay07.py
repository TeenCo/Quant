"""Round 7 entry point for original-clock schedules. No search or selection."""
import json
from quality07 import (guarded, Tape, Engine, BATCH, DEST, OUT, np, sha, Path)
from batch_replay import COLUMNS

class Replay07:
    def __init__(self,key,workers=2):
        report=json.loads((OUT/'report.json').read_text())
        spec=json.loads((DEST/'plan.json').read_text())
        if key not in {row[0] for row in spec['cells']}:
            raise ValueError('Cell outside the audited grid')
        if (sha(DEST/'plan.json')!=report['inputs'] or
            sha(Path(__file__).with_name('quality07.py'))!=report['script'] or
            report['guarded_exit_errors']!=0):
            raise ValueError('Repeat quality audit')
        for file,h in spec['inputs'].items():
            if sha(file)!=h:raise ValueError('Changed input '+file)
        original=Tape.load(BATCH/'grid'/key)
        self.n=len(original.bars)
        self.tape=guarded(original)
        self.index=self.tape.bars[:,17].astype(int)
        self.engine=Engine(self.tape,workers=workers)

    def execute(self,actions):
        """Return full metrics and a retrospective review mask. Retain both."""
        x=np.asarray(actions)
        if (x.ndim not in (1,2) or x.shape[-1]!=self.n or x.dtype!=np.int8
                or not x.size or x.min() < -1 or x.max()>1):
            raise ValueError('Expected signed int8 schedules on original clock')
        rows=self.engine.execute(x[...,self.index])
        review=(rows[:,COLUMNS.index('suspect_trades')]>0)|(rows[:,COLUMNS.index('exit_size_failures')]>0)
        return rows,review

