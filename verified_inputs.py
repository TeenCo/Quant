"""Normalize separately licensed development inputs. Never fetch data or backdate it."""
from datetime import datetime,timezone
import math
from collections import defaultdict
import numpy as np
from parameter_engine import seconds,book_stream
from research_engine import STOP,TICKS


def clock(event):
    observed=seconds(event["observed"])
    released=seconds(event["published"])
    received=seconds(event["received"])
    latency=float(event.get("processing_seconds",0))
    available=max(released,received)+latency
    if not observed<=released<=received or latency<0 or not available<STOP.timestamp():
        raise ValueError("Invalid publication, receipt or processing time")
    return datetime.fromtimestamp(available,timezone.utc).isoformat()


def normalized(events):
    """Streaming macro/option quote transforms with explicit vintage and identity."""
    last={}
    vintage={}
    for e in events:
        at=clock(e)
        source=e["source"]
        if not source or seconds(at)<=last.get(source,0):
            raise ValueError("Missing or non-monotone source")
        last[source]=seconds(at)
        fields={}
        if e["kind"]=="macro":
            key=(source,e["observed"])
            revision=int(e["revision"])
            if revision<=vintage.get(key,-1):
                raise ValueError("Repeated or older revision")
            vintage[key]=revision
            fields["value"]=float(e["value"])
            if "consensus" in e:
                if revision!=0 or seconds(e["consensus_available"])>=seconds(e["published"]):
                    raise ValueError("Surprise requires an earlier consensus and initial release")
                fields["surprise"]=fields["value"]-float(e["consensus"])
        elif e["kind"]=="option":
            bid,ask=float(e["bid"]),float(e["ask"])
            expiry=datetime.fromisoformat(e["expiry"])
            if (not e["contract_id"] or not source.endswith("."+e["contract_id"]) or
                expiry.tzinfo is None or expiry.timestamp()<=seconds(at) or
                e["right"] not in ("call","put") or not 0<=bid<=ask or
                not 0<float(e["strike"])<math.inf or not 0<float(e["underlying"])<math.inf):
                raise ValueError("Crossed, expired or unidentified option")
            identity=(e["underlying_symbol"],e["expiry"],e["right"],float(e["strike"]))
            if vintage.setdefault(source,identity)!=identity:
                raise ValueError("Contract identity changed")
            fields.update(mid=(bid+ask)/2,spread=ask-bid,
                          moneyness=float(e["underlying"])/float(e["strike"]))
            if "iv" in e:
                fields["iv"]=float(e["iv"])
                if fields["iv"]<0:
                    raise ValueError("Negative implied volatility")
        else:
            raise ValueError("Unknown observation type")
        for name,value in fields.items():
            if not math.isfinite(value):
                raise ValueError("Nonfinite observation")
            yield dict(source=source+"."+name,observed=e["observed"],available=at,value=value)


def replay(events,depth=50,max_levels=5000):
    """Reconstruct normalized, absolute-size books with strict previous-update linkage."""
    states={}
    if not 1<=depth<=max_levels:
        raise ValueError("Invalid replay depth")
    for e in events:
        symbol=e["symbol"]
        venue=e["venue"]
        if not venue or symbol not in TICKS or symbol=="MOCK":
            raise ValueError("Unknown book")
        key=(venue,symbol)
        at=clock(e)
        reset=e["kind"]=="snapshot"
        if key in states and seconds(at)<=states[key][1]:
            raise ValueError("Non-monotone arrival")
        if reset:
            bids,asks={},{}
        else:
            if key not in states or e["kind"]!="delta":
                raise ValueError("Missing snapshot")
            seq,_,bids,asks=states[key]
            if e["previous_id"]!=seq or e["id"]<=seq:
                raise ValueError("Book gap or duplicate. Require a new snapshot")
        for levels,updates in ((bids,e["bids"]),(asks,e["asks"])):
            for price,size in updates:
                price,size=float(price),float(size)
                if not 0<price<math.inf or not 0<=size<math.inf:
                    raise ValueError("Invalid book level")
                if size==0:
                    levels.pop(price,None)
                else:
                    levels[price]=size
            if len(levels)>max_levels or len(levels)<depth:
                raise ValueError("Insufficient depth or memory limit exceeded")
        if max(bids)>=min(asks):
            raise ValueError("Crossed book")
        states[key]=(e["id"],seconds(at),bids,asks)
        yield dict(symbol=symbol,venue=venue,observed=e["observed"],available=at,
                   reset=reset,bids=sorted(bids.items(),reverse=True)[:depth],asks=sorted(asks.items())[:depth],
                   buy_volume=float(e["buy_volume"]),sell_volume=float(e["sell_volume"]))


def depth_features(events,depths=(1,5,10,20,50)):
    def checked():
        venue=None
        for e in replay(events,max(depths)):
            venue=venue or e["venue"]
            if venue!=e["venue"]:
                raise ValueError("Use one venue per output feature stream")
            yield e
    yield from book_stream(checked(),depths)


def calibrate(fills,cut,min_count=20):
    """Estimate per-fill effective fees separately from adverse price shortfall."""
    groups=defaultdict(lambda:[[],[]])
    split=seconds(cut)
    for f in fills:
        symbol=f["symbol"]
        at=seconds(f["timestamp"])
        ref,price,qty,fee=map(float,(f["reference"],f["fill"],f["quantity"],f["fee"]))
        sign={"buy":1,"sell":-1}[f["side"]]
        if symbol not in TICKS or symbol=="MOCK" or at>=STOP.timestamp() or min(ref,price,qty)<=0 or fee<0 or not np.isfinite([ref,price,qty,fee]).all():
            raise ValueError("Invalid fill")
        groups[symbol][int(at>=split)].append((fee/(price*qty),sign*(price-ref)/TICKS[symbol]))
    result={}
    for k,(fit,test) in groups.items():
        if min(len(fit),len(test))<min_count:
            raise ValueError("Need separate calibration and evaluation samples")
        rate=float(np.mean(fit,axis=0)[0])
        result[k]=dict(fee_rate=rate,cut=cut,fit=len(fit),evaluation=len(test),
            fee_error_bps=float(10000*(np.mean(test,axis=0)[0]-rate)),
            observed_adverse_ticks=float(np.mean(test,axis=0)[1]),model_ticks=1)
    return result


if __name__=="__main__":
    import argparse,csv,json
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("kind",choices=["releases","depth","fills"])
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--cut")
    args=p.parse_args()
    with args.source.open(encoding="utf8") as file:
        records=(json.loads(line) for line in file)
        if args.kind=="fills":
            if not args.cut:
                p.error("Specify --cut for calibration")
            result=calibrate(records,args.cut)
            with args.output.open("x") as out:
                json.dump(result,out,indent=2)
        else:
            import tempfile
            with tempfile.TemporaryFile(mode="w+t",newline="") as buf:
                writer=csv.DictWriter(buf,fieldnames=("source","observed","available","value"))
                writer.writeheader()
                writer.writerows(depth_features(records) if args.kind=="depth" else normalized(records))
                buf.seek(0)
                import shutil
                with args.output.open("x",newline="") as out:
                    shutil.copyfileobj(buf,out)
