"""Cache November 2020 through October 2025 without modifying the pilot."""
from pathlib import Path
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor

CACHE = Path("market_data/history/raw")
MONTHS = [f"{i//12}-{1+i%12:02d}" for i in range(2020*12+10,2025*12+10)]


def archive(symbol,month):
    if symbol=="EURUSD":
        name = f"EURUSD_{month}.parquet"
        old = Path("market_data/common")/name
        url = "https://huggingface.co/datasets/Henrik404/dukascopy-ticks/resolve/main/data/EURUSD/"+name
    else:
        name = f"{symbol}-1m-{month}.zip"
        old = Path("market_data/binance")/symbol/"archives"/name
        url = f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/1m/"+name
    return (old if old.is_file() else CACHE/name),url


def fetch(job):
    symbol,month = job
    path,url = archive(symbol,month)
    for suffix in ([".CHECKSUM",""] if symbol!="EURUSD" else [""]):
        dest = Path(str(path)+suffix)
        if dest.exists():
            continue
        tmp = Path(str(dest)+".part")
        subprocess.run(["curl.exe","-fsSL","--max-filesize","90000000","--retry","2",
                        "--max-time","120",url+suffix,"-o",str(tmp)],check=True)
        tmp.replace(dest)
    if symbol=="EURUSD":
        with path.open("rb") as f:
            if f.read(4)!=b"PAR1": raise ValueError(path)
            f.seek(-4,2)
            if f.read()!=b"PAR1": raise ValueError(path)
    elif hashlib.sha256(path.read_bytes()).hexdigest()!=Path(str(path)+".CHECKSUM").read_text().split()[0]:
        raise ValueError(path)
    return path.stat().st_size


if __name__=="__main__":
    CACHE.mkdir(parents=True,exist_ok=True)
    total = 0
    failed = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i,month in enumerate(MONTHS):
            jobs = {s:pool.submit(fetch,(s,month)) for s in ("BTCUSDT","ETHUSDT","EURUSD")}
            for s,job in jobs.items():
                try: total+=job.result()
                except Exception as error:
                    print(s,month,error,flush=True)
                    failed.append((s,month))
            if i%5==4: print(month,total,failed,flush=True)
    if failed: raise SystemExit(1)
