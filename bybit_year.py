"""Download Bybit spot 200-level daily updates. Keep ZIPs compressed and resumable."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import shutil
import threading
import time
import urllib.request
import urllib.error
import zipfile
from pathlib import Path

START=dt.date(2025,7,1)
ROOT=Path("market_data/bybit_spot_200")
RESERVE=25*1024**3
LOCK=threading.Lock()
WORKERS=5


def archive(symbol,date):
    name=f"{date}_{symbol}_ob200.data.zip"
    return ROOT/symbol/name,f"https://quote-saver.bycsi.com/orderbook/spot/{symbol}/{name}"


def inspect(path,symbol,date):
    with zipfile.ZipFile(path) as z:
        info,=z.infolist()
        if info.file_size < 1000: raise ValueError("tiny archive")
        with z.open(info) as s:
            first=json.loads(s.readline(1000000))
            second=json.loads(s.readline(1000000))
        data=first["data"]
        if first["type"]!="snapshot" or data["s"]!=symbol or second["topic"]!=first["topic"]:
            raise ValueError("snapshot or symbol")
        if first["topic"]!=f"orderbook.200.{symbol}" or min(len(data[k]) for k in ("b","a"))<2:
            raise ValueError("depth")
        if dt.datetime.fromtimestamp(first["ts"]/1000,dt.timezone.utc).date()!=date:
            raise ValueError("date")
        if not float(data["b"][0][0])<float(data["a"][0][0]):
            raise ValueError("crossed")
        return dict(first_ts=first["ts"],second_type=second["type"],uncompressed=info.file_size,
                    crc32=info.CRC,bids=len(data["b"]),asks=len(data["a"]))


def download(job):
    symbol,date=job
    path,url=archive(symbol,date)
    meta=path.with_suffix(".json")
    tmp=path.with_suffix(".partial")
    if meta.exists() and path.exists() and json.loads(meta.read_text())["bytes"]==path.stat().st_size:
        return path.stat().st_size
    for attempt in range(4):
        try:
            if shutil.disk_usage(ROOT).free < RESERVE+WORKERS*500000000:
                raise RuntimeError("disk reserve reached")
            offset=tmp.stat().st_size if tmp.exists() else 0
            req=urllib.request.Request(url,headers={"Range":f"bytes={offset}-"} if offset else {})
            with urllib.request.urlopen(req,timeout=90) as response:
                if response.status==200:
                    offset=0
                    size=int(response.headers["Content-Length"])
                elif response.status==206:
                    content=response.headers["Content-Range"]
                    if not content.startswith(f"bytes {offset}-"): raise ValueError("partial response offset")
                    size=int(content.split("/")[-1])
                else: raise ValueError("unexpected status")
                if not 10000<size<=500000000: raise ValueError(f"unexpected size {size}")
                with tmp.open("ab" if offset else "wb") as file:
                    shutil.copyfileobj(response,file,1024*1024)
            if tmp.stat().st_size!=size: raise OSError("short transfer")
            details=inspect(tmp,symbol,date)
            with tmp.open("rb") as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
            details.update(symbol=symbol,date=str(date),url=url,bytes=size,sha256=digest)
            tmp.replace(path)
            meta.write_text(json.dumps(details))
            return size
        except urllib.error.HTTPError as error:
            if error.code in (403,404): raise
            if error.code==416 and tmp.exists():
                tmp.replace(tmp.with_suffix(".incomplete"))
            if attempt==3: raise
            time.sleep(10*(attempt+1))
        except (OSError,ValueError,zipfile.BadZipFile) as error:
            if attempt==3: raise
            time.sleep(2**attempt)


def main():
    jobs=[(s,START+dt.timedelta(days=i)) for i in range(365) for s in ("BTCUSDT","ETHUSDT")]
    for s in ("BTCUSDT","ETHUSDT"): (ROOT/s).mkdir(exist_ok=True,parents=True)
    total=0
    failed=[]
    started=time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        for i in range(0,len(jobs),20):
            if shutil.disk_usage(ROOT).free < RESERVE+WORKERS*500000000: break
            runs={pool.submit(download,j):j for j in jobs[i:i+20]}
            for future in concurrent.futures.as_completed(runs):
                s,d=runs[future]
                try: total+=future.result()
                except Exception as error:
                    failed.append((s,str(d),str(error)))
                    print(failed[-1],flush=True)
            count=i+len(runs)-len(failed)
            print(count,total,int(time.monotonic()-started),flush=True)
            (ROOT/"status.json").write_text(json.dumps(dict(completed=count,bytes=total,failed=failed,
                 updated=dt.datetime.now(dt.timezone.utc).isoformat()),indent=2))
            if len(failed)>=10 and count<10: break
    if count!=730: raise SystemExit(1)


if __name__=="__main__":
    main()
