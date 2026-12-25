"""Download and checksum Binance spot monthly archives before aggregation."""
import csv
import hashlib
import io
import subprocess
import zipfile
from timeframes import ROOT, build


def minutes(symbol, months):
    cache = ROOT/"binance"/symbol/"archives"
    cache.mkdir(parents=True,exist_ok=True)
    for month in months:
        name = f"{symbol}-1m-{month}.zip"
        url = f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/1m/{name}"
        path = cache/name
        for suffix in (".CHECKSUM",""):
            target = cache/(name+suffix)
            if not target.exists():
                tmp = cache/(name+suffix+".partial")
                subprocess.run(["curl.exe","-fsSL","--retry","2","--max-time","60",url+suffix,"-o",str(tmp)],check=True)
                tmp.replace(target)
        if hashlib.sha256(path.read_bytes()).hexdigest() != (cache/(name+".CHECKSUM")).read_text().split()[0]:
            raise ValueError(f"Bad checksum {name}")
        with zipfile.ZipFile(path) as archive, archive.open(name[:-4]+".csv") as file:
            for row in csv.reader(io.TextIOWrapper(file)):
                unit = 1000000 if month >= "2025-01" else 1000
                t,rem = divmod(int(row[0]),unit)
                if rem or int(row[6]) != (t+60)*unit-1:
                    raise ValueError("Invalid minute boundary")
                yield (t,*(float(v) for v in row[1:6]))


if __name__ == "__main__":
    months = ["2025-01","2025-02","2025-03"]
    for symbol in ("BTCUSDT","ETHUSDT"):
        build(ROOT/"binance"/symbol, minutes(symbol,months), 60,
              dict(venue="Binance spot",symbol=symbol,months=months,interval="1m"))
