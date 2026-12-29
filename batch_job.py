"""Build and run explicitly declared fixed batches. No rule search, scoring feedback or ranking."""
import argparse,json,math,shutil
from pathlib import Path
import numpy as np
from batch_replay import ROOT,Tape,Limits
from schedule_bank import ScheduleBank,archive,hashfile
from screen_tape import compile_tape
from sequential_screen import Rule,Venue,ExitPolicy,Series,load_series,screening_venue,book_data


def prepare(plan,folder):
    if set(plan)-{'frame','rules','limits','mode','book','start','until'}:
        raise ValueError('Unknown plan fields')
    rules=[]
    for spec in plan['rules']:
        r=dict(spec)
        r['venue']=screening_venue(r['symbol']) if r.get('venue','screen')=='screen' else Venue(**r['venue'])
        r['exits']=ExitPolicy(**r.get('exits',{}))
        rules.append(Rule(**r))
    def read(symbol,frame):
        return Series(symbol,frame,load_series(symbol,frame,plan.get('start'),plan.get('until')))
    symbols={r.symbol for r in rules}|{r.peer for r in rules if r.peer}
    data={s:read(s,plan['frame']) for s in sorted(symbols)}
    higher={r.symbol:read(r.symbol,r.higher) for r in rules if r.higher}
    book=book_data(plan['book']) if plan.get('book') else {}
    tape=compile_tape(data,rules,higher,book)
    # A default entry schedule is required to be feasible using the declared inputs.
    tape.actions({r.symbol:(r.family,r.regime) for r in rules})
    tape.meta['limits']=vars(Limits(**plan.get('limits',{})))
    tape.meta['mode']=plan.get('mode','neural')
    if tape.meta['mode'] not in ('neural','frequency','fixed','capped'):
        raise ValueError('Unknown sizing mode')
    tape.save(folder)


def partition(job,parts,index):
    """Keep global schedule IDs stable across independent machines."""
    count=job['count']
    first=job.get('start',0)
    if (any(type(x)!=int for x in (count,first,parts,index)) or first<0
            or not 0<=index<parts<=count):
        raise ValueError('Require a nonempty range and zero-based part within parts')
    if first+count>math.comb(len(job['choices']),job.get('votes',1)):
        raise ValueError('Partition exceeds the supplied bank')
    lo=count*index//parts
    hi=count*(index+1)//parts
    return dict(job,start=first+lo,count=hi-lo)


def audit_parts(folder,job,output,parts):
    """Read-only check of the range, common inputs and every stored shard."""
    partition(job,parts,0)
    tape_hash=hashfile(folder/'manifest.json')
    common=None
    for i in range(parts):
        path=output/f'part_{i:06d}'
        expected=partition(job,parts,i)
        if json.loads((path/'request.json').read_text())!=expected:
            raise ValueError('Different request or missing range')
        spec=json.loads((path/'job.json').read_text())
        first,count=spec.pop('start'),spec.pop('count')
        if ((first,count)!=(expected['start'],expected['count']) or spec['tape']!=tape_hash
                or hashfile(path/'bank.i8')!=spec['bank'] or (common is not None and common!=spec)):
            raise ValueError('Mismatched schedule IDs, tape, bank or build')
        common=spec
        chunk=spec['chunk']
        for lo in range(first,first+count,chunk):
            file=path/f'{lo:016}.f32'
            stamp=json.loads(file.with_suffix('.json').read_text())
            n=min(chunk,first+count-lo)
            if (stamp['first']!=lo or stamp['rows']!=n or file.stat().st_size!=4*n*len(spec['columns'])
                    or hashfile(file)!=stamp['sha256']):
                raise ValueError(f'Invalid result shard {file}')
    return job['count']


def run(folder,job,output):
    if set(job)-{'choices','start','count','votes','workers','compact'}:
        raise ValueError('Unexpected fields. Change forecast dependencies only by preparing a new tape.')
    tape=Tape.load(folder)
    if type(job.get('compact',False)) is not bool:
        raise ValueError('compact must be boolean')
    # This CLI only takes schedules assembled from the registered causal families.
    choices=job['choices']
    if not choices:raise ValueError('No supplied decisions')
    matrix=np.stack([tape.actions(row) for row in choices])
    bank=ScheduleBank(matrix,job.get('votes',1))
    start=job.get('start',0)
    count=job['count']
    if type(count)!=int or type(start)!=int or count<=0 or start<0 or start+count>bank.count:
        raise ValueError('Specify a bounded count within the bank')
    if not output.exists():
        output.mkdir(parents=True)
    spec=output/'request.json'
    if spec.exists() and json.loads(spec.read_text())!=job:
        raise ValueError('Use a new folder for a different request')
    if not spec.exists():
        with spec.open('x') as f:json.dump(job,f,indent=2)
    need=count*(24 if job.get('compact') else 56)+matrix.nbytes
    if need>shutil.disk_usage(output).free+sum(f.stat().st_size for f in output.glob('*.f32')):
        raise ValueError('Insufficient free space for the result index')
    archive(folder,bank,output,start,count,workers=job.get('workers',2),
            mode=tape.meta['mode'],limits=Limits(**tape.meta['limits']),compact=job.get('compact',False))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    subs=parser.add_subparsers(dest='op',required=True)
    build=subs.add_parser('prepare')
    build.add_argument('plan',type=Path)
    build.add_argument('tape',type=Path)
    submit=subs.add_parser('run')
    submit.add_argument('tape',type=Path)
    submit.add_argument('request',type=Path)
    submit.add_argument('output',type=Path)
    submit.add_argument('--parts',type=int)
    submit.add_argument('--part',type=int)
    audit=subs.add_parser('audit-parts')
    audit.add_argument('tape',type=Path)
    audit.add_argument('request',type=Path)
    audit.add_argument('output',type=Path)
    audit.add_argument('--parts',type=int,required=True)
    args=parser.parse_args()
    if args.op=='prepare':
        prepare(json.loads(args.plan.read_text()),args.tape)
    elif args.op=='audit-parts':
        print('Verified rows',audit_parts(args.tape,json.loads(args.request.read_text()),args.output,args.parts))
    else:
        job=json.loads(args.request.read_text())
        if (args.part is None)!=(args.parts is None):
            parser.error('Supply --parts and --part together')
        if args.parts is not None:
            job=partition(job,args.parts,args.part)
            args.output=args.output/f'part_{args.part:06d}'
        run(args.tape,job,args.output)
