"""Windows-only production guard. No child work processes or unmetered writes."""
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import shutil
import threading
import time


def memory_job(limit):
    from ctypes import wintypes as w
    class Basic(ct.Structure):
        _fields_ = [('process',ct.c_longlong),('job',ct.c_longlong),('flags',w.DWORD),
                    ('minimum',ct.c_size_t),('maximum',ct.c_size_t),('active',w.DWORD),
                    ('affinity',ct.c_size_t),('priority',w.DWORD),('scheduling',w.DWORD)]
    class Extended(ct.Structure):
        _fields_ = [('basic',Basic),('io',ct.c_ulonglong*6),('process',ct.c_size_t),
                    ('job',ct.c_size_t),('peak',ct.c_size_t),('total',ct.c_size_t)]
    k = ct.WinDLL('kernel32',use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.SetInformationJobObject.argtypes = [w.HANDLE,w.DWORD,ct.c_void_p,w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE,w.HANDLE]
    handle = k.CreateJobObjectW(None,None)
    info = Extended()
    info.basic.flags = 0x200 | 0x8  # job memory and active process count
    info.basic.active = 1
    info.job = limit
    if not handle or not k.SetInformationJobObject(handle,9,ct.byref(info),ct.sizeof(info)):
        raise ct.WinError(ct.get_last_error())
    if not k.AssignProcessToJobObject(handle,w.HANDLE(-1)):
        raise ct.WinError(ct.get_last_error())
    return handle


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic(path,data):
    temp = path.with_suffix(path.suffix+'.tmp')
    with temp.open('wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp,path)


class Guard:
    def __init__(self,root,budget,identity):
        import msvcrt
        self.root = Path(root)
        self.b = budget
        self.stop = threading.Event()
        self.start = time.monotonic()
        self.root.mkdir(parents=True,exist_ok=True)
        self.lock = (self.root/'run.lock').open('a+b')
        try:
            self.lock.seek(0)
            msvcrt.locking(self.lock.fileno(),msvcrt.LK_NBLCK,1)
            self.initialize(identity)
        except BaseException:
            self.lock.close()
            raise

    def initialize(self,identity):
        budget = self.b
        self.identity = identity
        self.journal = self.root/'clock.json'
        self.base = 0
        if self.journal.exists():
            saved = json.loads(self.journal.read_bytes())
            if saved['identity']!=identity:
                raise ValueError('Changed execution identity')
            self.base = saved['charged']
            if not 0<=self.base<=budget['active_seconds']:
                raise ValueError('Invalid clock')
        elif any(p.name!='run.lock' for p in self.root.iterdir()):
            raise ValueError('Missing clock')
        self.used = sum(p.stat().st_size for p in self.root.iterdir())
        self.reserve()
        self.monitor = threading.Thread(target=self.watch,daemon=True)
        self.monitor.start()

    def elapsed(self):
        return self.base+time.monotonic()-self.start

    def check(self,extra=0):
        if self.elapsed()>=self.b['active_seconds']:
            raise TimeoutError('Active time exhausted')
        if self.used+extra+65536>self.b['max_output_bytes']:
            raise OSError('Output cap')
        if shutil.disk_usage(self.root).free < self.b['reserve_free_bytes']+extra+65536:
            raise OSError('Disk reserve')

    def clock(self,charged):
        atomic(self.journal,json.dumps(dict(identity=self.identity,charged=charged)).encode())

    def reserve(self):
        self.check()
        self.until = min(self.elapsed()+60,self.b['active_seconds'])
        self.clock(self.until)

    def watch(self):
        try:
            while not self.stop.wait(.2):
                self.check()
                if self.elapsed()>=self.until-5 and self.until<self.b['active_seconds']:
                    self.reserve()
        except BaseException:
            os._exit(75)  # charge reservation, leave interrupted writes uncommitted

    def write(self,path,data):
        self.check(len(data))
        old = sum(p.stat().st_size for p in (path,path.with_suffix(path.suffix+'.tmp')) if p.exists())
        atomic(path,data)
        self.used += len(data)-old

    def close(self):
        self.stop.set()
        self.monitor.join()
        # On watchdog failure the process exits without refunding the reservation.
        self.clock(min(self.elapsed(),self.b['active_seconds']))
        self.lock.close()


class Store:
    def __init__(self,guard):
        self.guard = guard

    def read(self,name,required=True):
        self.guard.check()
        p = self.guard.root/name
        marker = p.with_suffix('.ok')
        if not marker.exists():
            if required:
                raise ValueError('Incomplete '+name)
            return None
        meta = json.loads(marker.read_bytes())
        if meta['name']!=name or meta['identity']!=self.guard.identity or p.stat().st_size!=meta['size']:
            raise ValueError('Wrong checkpoint '+name)
        if meta['size']>128<<20:
            raise ValueError('Oversized checkpoint')
        data = p.read_bytes()
        if digest(data)!=meta['sha']:
            raise ValueError('Damaged checkpoint '+name)
        return data

    def commit(self,name,data):
        p = self.guard.root/name
        if p.with_suffix('.ok').exists():
            raise FileExistsError(name)
        self.guard.write(p,data)
        if digest(p.read_bytes())!=digest(data):
            raise OSError('Readback failed')
        self.guard.write(p.with_suffix('.ok'),json.dumps(dict(name=name,size=len(data),
                         identity=self.guard.identity,sha=digest(data))).encode())
