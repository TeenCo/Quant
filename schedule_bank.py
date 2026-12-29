"""Replayable, fixed-order capacity jobs. No performance-driven selection."""
import ctypes as ct
import math,json,os,hashlib
from pathlib import Path
import numpy as np
from batch_replay import COLUMNS,DLL,Engine,ROOT,Tape,digest

# Compact records index immutable schedules. No rounding inside the simulation.
INDEX_FIELDS=('net sharpe drawdown trades pf rr cash halted suspect_trades exit_size_failures '
              'peak_entry_risk scored brier ev_abs_error').split()
BANK_DLL=ROOT/'bank.dll'
FUSED_DLL=ROOT/'fused_v6.dll'
V2_DLL=ROOT/'fused_v2.dll'
V2_SOURCE='b5658f5735a55995b32d7b6e58ab2f2a99a80d6865c7cde48d7062a7734fac41'
V1_DLL=ROOT/'fused.dll'
V1_SOURCE='6cccb31d2401923473894168696bf12a20f9433d6908eaac0b8c339884aec0dc'
LEGACY_SOURCE='013ae6b8050f74b976bafb8b0c10a53467f162388c7d72e24d2a50c6c091b7cd'
OLDER_BUILDS={V1_SOURCE:V1_DLL,V2_SOURCE:V2_DLL}


def fused_scores(engine,bank,start,count):
    """Run bounded, disjoint combination ranges with no Python action matrix."""
    if engine.n!=bank.rows.shape[1] or not 0<=start<start+count<=bank.count:
        raise ValueError('Invalid fused range')
    step=(count+engine.workers-1)//engine.workers
    width=len(bank.rows)
    starts=np.array([combinations_at(i,1,width,bank.votes)[0]
                     for i in range(start,start+count,step)],dtype=np.uintp)
    result=np.empty((count,len(COLUMNS)))
    fn=ct.CDLL(str(getattr(engine,'fused_library',FUSED_DLL).resolve())).fused_batch
    fn.argtypes=[ct.c_size_t]*6+[ct.c_void_p]*8
    fn.restype=ct.c_int
    t=engine.tape
    args=(t.events,t.bars,t.terms,t.forecasts,engine.params,bank.rows,starts,result)
    if fn(engine.n,count,engine.k,engine.workers,width,bank.votes,*(x.ctypes.data for x in args)):
        raise ValueError('Fused replay failed')
    return result


def hashfile(path):
    with open(path,'rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()


def combinations_at(start,count,width,votes):
    """Unrank a consecutive range of lexicographic combinations without scanning preceding IDs."""
    if not (1<=votes<=width and 0<=start and 0<count<=math.comb(width,votes)-start):
        raise ValueError('Invalid range')
    items=[]
    left=start
    for pos in range(votes):
        i=items[-1]+1 if items else 0
        while True:
            size=math.comb(width-i-1,votes-pos-1)
            if left<size:break
            left-=size
            i+=1
        items.append(i)
    result=np.empty((count,votes),np.int32)
    for row in result:
        row[:]=items
        for i in range(votes-1,-1,-1):
            if items[i]<width-votes+i:
                items[i]+=1
                for j in range(i+1,votes):items[j]=items[j-1]+1
                break
    return result


class ScheduleBank:
    """Optional fixed quorum over caller-supplied causal signed decisions, or direct rows."""
    def __init__(self,conditions,votes=1):
        a=np.asarray(conditions)
        if (a.ndim!=2 or a.dtype!=np.int8 or not a.size or a.min()<-1 or a.max()>1
                or type(votes)!=int or not 1<=votes<=min(len(a),63) or votes%2!=1):
            raise ValueError('Expected signed int8 condition rows and an odd quorum width')
        self.rows=np.ascontiguousarray(a)
        self.votes=votes
        self.count=math.comb(len(a),votes)
        if votes>1:
            self.fn=ct.CDLL(str(BANK_DLL.resolve())).votes
            self.fn.argtypes=[ct.c_size_t]*4+[ct.c_void_p]*3
            self.fn.restype=ct.c_int

    def actions(self,start,count):
        if self.votes==1:
            if not 0<=start<start+count<=self.count:raise ValueError('Invalid schedule range')
            return self.rows[start:start+count]
        if not (0<=start and 0<count<=self.count-start):raise ValueError('Invalid schedule range')
        first=combinations_at(start,1,len(self.rows),self.votes).astype(np.uintp)
        width,n=self.rows.shape
        out=np.empty((count,n),np.int8)
        if self.fn(n,width,self.votes,count,self.rows.ctypes.data,first.ctypes.data,out.ctypes.data):
            raise ValueError('Schedule generation failed')
        return out


def archive(tape_dir,bank,folder,start,count,*,workers=2,chunk=65536,mode='neural',limits=None,compact=False,fused=None):
    """Append independently recoverable shards in ID order. Existing jobs must match."""
    from screen_tape import Limits
    folder=Path(folder)
    tape_dir=Path(tape_dir)
    tape=Tape.load(tape_dir)
    engine=Engine(tape,limits or Limits(),mode,workers)
    if not 0<=start<start+count<=bank.count or bank.rows.shape[1]!=engine.n or chunk<=0:
        raise ValueError('Bank, range or chunk mismatch')
    folder.mkdir(parents=True,exist_ok=True)
    columns=INDEX_FIELDS[:6] if compact else INDEX_FIELDS
    keep=[COLUMNS.index(k) for k in columns]
    spec=dict(start=start,count=count,chunk=chunk,votes=bank.votes,columns=columns,
              generator=hashfile(BANK_DLL) if bank.votes>1 else None,
              mode=mode,limits=vars(engine.limits),bank=digest(memoryview(bank.rows)),
              shape=list(bank.rows.shape),library=hashfile(DLL),tape=hashfile(tape_dir/'manifest.json'),
              source=hashfile(Path(__file__)),wrapper=hashfile(Path(__file__).with_name('batch_replay.py')))
    manifest=folder/'job.json'
    prior=json.loads(manifest.read_text()) if manifest.exists() else None
    if fused is None:
        fused='fused' in prior if prior else FUSED_DLL.exists()
    if fused:
        engine.fused_library=FUSED_DLL
        if prior and prior['source'] in OLDER_BUILDS:
            engine.fused_library=OLDER_BUILDS[prior['source']]
            spec['source']=prior['source']
        spec['fused']=hashfile(engine.fused_library)
    elif prior and prior['source'] in OLDER_BUILDS:
        spec['source']=prior['source']
    elif prior and prior['source']==LEGACY_SOURCE:
        spec['source']=LEGACY_SOURCE
    if manifest.exists():
        if json.loads(manifest.read_text())!=spec or hashfile(folder/'bank.i8')!=spec['bank']:
            raise ValueError('Cannot resume with altered inputs')
    else:
        with (folder/'bank.i8').open('xb') as f:bank.rows.tofile(f)
        with manifest.open('x') as f:json.dump(spec,f,indent=2)
    batch=min(8192,max(1,4_000_000//engine.n))
    if fused:
        # Native workers keep one signal vector each. Only the output grows with count.
        batch=65536
    for lo in range(start,start+count,chunk):
        length=min(chunk,start+count-lo)
        file=folder/f'{lo:016}.f32'
        stamp=file.with_suffix('.json')
        if stamp.exists():
            mark=json.loads(stamp.read_text())
            if (mark['first'],mark['rows'],mark['sha256'])!=(lo,length,hashfile(file)):
                raise ValueError('Damaged shard')
            continue
        partial=file.with_suffix('.partial')
        full=hashlib.sha256()
        with partial.open('wb') as fp:
            for j in range(lo,lo+length,batch):
                size=min(batch,lo+length-j)
                scores=fused_scores(engine,bank,j,size) if fused else engine.execute(bank.actions(j,size))
                full.update(memoryview(scores))
                selected=scores[:,:6] if compact else scores[:,keep]
                fp.write(memoryview(selected.astype('<f4',order='C')))
            fp.flush()
            os.fsync(fp.fileno())
        partial.replace(file)
        m=stamp.with_suffix('.tmp')
        m.write_text(json.dumps(dict(first=lo,rows=length,sha256=hashfile(file),full_sha256=full.hexdigest())))
        m.replace(stamp)


def recover(tape_dir,folder,index):
    from screen_tape import Limits
    folder=Path(folder)
    job=json.loads((folder/'job.json').read_text())
    if not job['start']<=index<job['start']+job['count']:raise ValueError('Outside job')
    if (hashfile(Path(tape_dir)/'manifest.json')!=job['tape'] or hashfile(DLL)!=job['library']
        or (job['votes']>1 and hashfile(BANK_DLL)!=job['generator'])
        or (job['source'] not in (hashfile(Path(__file__)),*OLDER_BUILDS) and ('fused' in job or job['source']!=LEGACY_SOURCE))
        or ('fused' in job and hashfile(OLDER_BUILDS.get(job['source'],FUSED_DLL))!=job['fused'])
        or hashfile(Path(__file__).with_name('batch_replay.py'))!=job['wrapper']
        or hashfile(folder/'bank.i8')!=job['bank']):
        raise ValueError('Replay inputs differ')
    bank=ScheduleBank(np.memmap(folder/'bank.i8',mode='r',dtype='i1',shape=tuple(job['shape'])),job['votes'])
    engine=Engine(Tape.load(tape_dir),Limits(**job['limits']),job['mode'])
    out,trace=engine.execute(bank.actions(index,1),True)
    lo=index-(index-job['start'])%job['chunk']
    file=folder/f'{lo:016}.f32'
    if hashfile(file)!=json.loads(file.with_suffix('.json').read_text())['sha256']:
        raise ValueError('Corrupt results')
    width=len(job['columns'])
    row=np.fromfile(file,dtype='<f4',count=width,offset=(index-lo)*width*4)
    np.testing.assert_array_equal(row,np.array([out[k] for k in job['columns']],dtype='<f4'))
    return out,trace
