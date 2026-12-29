"""New clock and feature interface for the reconciled Round 7 grid."""
from reconciled07 import OUT, np, pd, Engine, COLUMNS, tape, sha, json, plan, DEST, flow, Path

class ReconciledReplay07:
    def __init__(self,key,workers=2):
        spec,_=plan()
        if spec!=json.loads((DEST/'plan.json').read_text()):
            raise ValueError('Baseline changed')
        cells={k:(s,f) for k,s,f in spec['cells']}
        if key not in cells:raise ValueError('Unaudited cell')
        evidence=json.loads((OUT/'replay.json').read_text())
        if evidence['exit_errors'] or evidence['original_plan']!=sha(DEST/'plan.json'):
            raise ValueError('Repeat reconciliation')
        for p,h in evidence['hashes'].items():
            if sha(p)!=h:raise ValueError('Stale audit '+p)
        self.tape=tape(key,*cells[key])
        meta=pd.read_csv(OUT/'features.csv').set_index('key')
        path=OUT/(key+'.npz')
        if sha(path)!=meta.loc[key,'sha256']:raise ValueError('Damaged features')
        with np.load(path) as a:
            self.start=a['start']
            self.eligible=a['eligible']
            self.values=a['values']
        self.names=tuple(flow.NAMES)
        if (self.values.shape!=(len(self.start),len(self.names))
            or not np.array_equal(self.tape.bars[:,14],self.start)
            or not np.array_equal(self.tape.bars[:,0]==0,self.eligible)):
            raise ValueError('Clock mismatch')
        self.engine=Engine(self.tape,workers=workers)

    def execute(self,actions,*,start):
        if not np.array_equal(start,self.start):raise ValueError('Use the reconciled clock')
        rows=self.engine.execute(actions)
        review=(rows[:,COLUMNS.index('suspect_trades')]>0)|(rows[:,COLUMNS.index('exit_size_failures')]>0)
        return rows,review

    def review_causes(self,actions,*,start):
        """One original signed schedule. Return post-replay trade counts by reason."""
        from interruptions07 import events, bar_causes, attribute
        if not np.array_equal(start,self.start):raise ValueError('Use the reconciled clock')
        s,=self.tape.meta['symbols']
        key,=[k for k,symbol,frame in plan()[0]['cells'] if (symbol,frame)==(s,self.tape.meta['frame'])]
        issues=bar_causes(key,self.tape,events(),pd.read_csv(OUT/'aapl_disputes.csv'))
        reasons={r['index']:r['causes'].split('+') for r in issues}
        out,tr=self.engine.execute(actions,True)
        counts=attribute(tr,self.tape.bars[:,2],reasons)
        if sum(counts.values())!=out['suspect_trades']:raise ValueError('Unclassified observations')
        return dict(counts)
