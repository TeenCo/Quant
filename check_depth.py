"""Read every compressed member to EOF for CRC, daily boundaries and counts."""
from bybit_year import ROOT, START, archive
import datetime as dt
import json
import sys
import time
import zipfile


def audit(symbol,day):
    path,_=archive(symbol,day)
    info=json.loads(path.with_suffix(".json").read_text())
    assert path.stat().st_size==info["bytes"]
    rows=snapshots=0
    tail=b""
    with zipfile.ZipFile(path) as z, z.open(z.infolist()[0]) as stream:
        while chunk:=stream.read(2**22):
            buf=tail+chunk
            cut=buf.rfind(b"\n",0,-1)+1
            if cut==0:
                tail=buf
                continue
            rows+=buf.count(b"\n",0,cut)
            snapshots+=buf.count(b'"type":"snapshot"',0,cut)
            tail=buf[cut:]
    lines=tail.splitlines()
    rows+=len(lines)
    snapshots+=tail.count(b'"type":"snapshot"')
    last=json.loads(lines[-1])
    start=int(dt.datetime.combine(day,dt.time(),dt.timezone.utc).timestamp()*1000)
    assert last["data"]["s"]==symbol and last["ts"]>info["first_ts"]
    assert last["topic"]=="orderbook.200."+symbol and rows>snapshots>=1
    return dict(symbol=symbol,day=str(day),bytes=info["bytes"],sha256=info["sha256"],
                first_delay_ms=info["first_ts"]-start,last_gap_ms=start+86400000-last["ts"],
                messages=rows,snapshots=snapshots,final_type=last["type"],crc_ok=True)


def run(wait):
    ledger=ROOT/"checks.jsonl"
    seen=set()
    if ledger.exists():
        for line in ledger.read_text().splitlines():
            r=json.loads(line)
            seen.add((r["symbol"],r["day"]))
    deadline=time.monotonic()+wait
    jobs=[(s,START+dt.timedelta(days=i)) for i in range(365) for s in ("BTCUSDT","ETHUSDT")]
    while True:
        for symbol,day in jobs:
            key=symbol,str(day)
            if key in seen: continue
            if not archive(symbol,day)[0].with_suffix(".json").exists(): continue
            result=audit(symbol,day)
            with ledger.open("a") as out:
                out.write(json.dumps(result)+"\n")
            seen.add(key)
            if len(seen)<=2 or len(seen)%50==0: print(len(seen),result,flush=True)
        if len(seen)==730 or time.monotonic()>=deadline: break
        time.sleep(20)
    print("verified",len(seen),flush=True)


if __name__=="__main__":
    run(int(sys.argv[1]) if len(sys.argv)>1 else 0)
