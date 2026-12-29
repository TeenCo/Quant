"""Resume checksum-verified monthly US stock inputs for Composite research."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, json, subprocess, shutil

ROOT = Path("market_data/composite")
REV = "c3caa828b462249015462ef9a13f20271fe1b873"
MONTHS = {r["path"][11:18]:r for r in json.loads(Path("market_data/months_us.json").read_text())
          if "2020-11" <= r["path"][11:18] <= "2025-10"}

def fetch(month):
    row = MONTHS[month]
    target = ROOT / (month+".parquet")
    part = target.with_suffix(".part")
    if not target.exists():
        if shutil.disk_usage(ROOT).free < 8_000_000_000:
            raise RuntimeError("Low disk space")
        url = f"https://huggingface.co/datasets/Ashutosh53/OHLCV-1m/resolve/{REV}/data/ohlcv_{month}.parquet"
        if not part.exists() or part.stat().st_size != row["size"]:
            subprocess.run(["curl.exe","-fsSL","--retry","4","--max-time","900","-C","-",url,"-o",str(part)],check=True)
    path = target if target.exists() else part
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=row["lfs"]["oid"]:
            raise ValueError(f"{month} checksum failed")
    if path == part:
        part.replace(target)
    print(month,"verified",flush=True)

if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    assert len(MONTHS)==60
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(fetch,m) for m in MONTHS]
        for job in jobs:
            job.result()
