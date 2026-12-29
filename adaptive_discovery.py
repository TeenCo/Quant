"""Adaptive proposal operators. Receives only a training panel and completed scores."""
import ast
from dataclasses import replace
import math
import random

import numpy as np


def expression(text,features):
    """Bounded arithmetic grammar. No Python evaluation, calls, subscripts or offsets."""
    if len(text)>300:
        raise ValueError("Expression too long")
    tree=ast.parse(text,mode="eval")
    if len(list(ast.walk(tree)))>48:
        raise ValueError("Expression too large")
    def visit(x):
        if isinstance(x,ast.Name) and x.id in features:
            return features[x.id]
        if isinstance(x,ast.Constant) and type(x.value) in (float,int) and abs(x.value)<=100:
            return float(x.value)
        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.USub):
            return -visit(x.operand)
        if isinstance(x,ast.BinOp):
            a,b=visit(x.left),visit(x.right)
            if isinstance(x.op,ast.Add): return a+b
            if isinstance(x.op,ast.Sub): return a-b
            if isinstance(x.op,ast.Mult): return a*b
            if isinstance(x.op,ast.Div): return a/np.where(np.abs(b)>1e-10,b,np.nan)
        raise ValueError("Unsupported expression")
    with np.errstate(over="ignore",invalid="ignore",divide="ignore"):
        result=visit(tree.body)
    if np.ndim(result)!=1:
        raise ValueError("Expression must depend on observations")
    return result


def semantic_key(s):
    return replace(s,entry=tuple(sorted(set(s.entry),key=repr)),exit=tuple(sorted(set(s.exit),key=repr)),
                   seed=s.seed if s.simulation!="none" else 0)


def mutate(a,b,rng,method):
    if method=="genetic":
        # Cross entry conditions and exits within a compatible market.
        parent=rng.choice([a,b])
        i=rng.randrange(len(a.entry))
        c=a.entry[i]
        n=max(3,c.lookback+rng.choice([-3,-2,-1,1,2,3]))
        if c.signal=="ma":
            n=max(c.fast+1,n)
        child=replace(c,lookback=n)
        return replace(a,entry=a.entry[:i]+(child,)+a.entry[i+1:],
                       holding=max(1,parent.holding+rng.choice([-1,0,1])),
                       exit=parent.exit if parent.leaders==a.leaders else a.exit)
    if method=="program":
        if a.leaders!=b.leaders:
            b=a
        terms=list(dict.fromkeys(a.entry+b.entry))
        chosen=tuple(rng.sample(terms,rng.randint(1,min(4,len(terms)))))
        return replace(a,entry=chosen,combine=rng.choice(["all","any"]))
    if method=="symbolic":
        terms=("momentum","trend","volatility","ret","spread")
        def subtree(s):
            existing=[c.formula for c in s.entry if c.signal=="formula" and len(c.formula)<32]
            return rng.choice(existing+list(terms))
        formula=f"({subtree(a)}{rng.choice('+-*/')}{subtree(b)})"
        from parameter_engine import Condition
        c=Condition("formula",rng.choice(["<",">"]),rng.choice([0.,.25,-.25]),
                    lookback=rng.choice([5,10,15,20]),scale="z",formula=formula)
        return replace(a,entry=(c,)+a.entry[1:])
    raise ValueError(method)


def bayesian_ucb(x,y,pool):
    """Bayesian ridge posterior with unit noise and a zero-mean isotropic prior."""
    x,y,pool=map(np.asarray,(x,y,pool))
    cov=np.linalg.solve(np.eye(x.shape[1])+x.T@x,np.eye(x.shape[1]))
    target=(y-y.mean())/max(y.std(),1e-8)
    mean=pool@(cov@(x.T@target))
    sd=np.sqrt(np.maximum(0,(pool@cov*pool).sum(1)))
    return mean+1.5*sd


class Discovery:
    def __init__(self,train,vector,seed,similarity=.995):
        if not .5<=similarity<=1:
            raise ValueError("Invalid similarity threshold")
        self.train,self.vector,self.seed,self.similarity=train,vector,seed,similarity
        self.signatures={}
        self.skipped=0

    def signature(self,s):
        key=semantic_key(s)
        if key not in self.signatures:
            e,l,_,_=self.train.prepare(s)
            self.signatures[key]=(np.packbits(e),np.packbits(l),s.holding,s.unit,s.stop,s.target,s.trailing)
        return self.signatures[key]

    def similar(self,s,others):
        a,b,*settings=self.signature(s)
        for other in others:
            if semantic_key(s)==semantic_key(other):
                return True
            c,d,*params=self.signature(other)
            if settings!=params or not np.array_equal(b,d):
                continue
            union=int(np.unpackbits(a|c).sum())
            if not union or np.unpackbits(a&c).sum()/union>=self.similarity:
                return True
        return False

    def propose(self,rows,specs,pool,limit=4):
        rng=random.Random(f"{self.seed}/adaptive/{len(rows)}")
        methods=("genetic","program","symbolic","bayesian")
        def priority(m):
            values=[np.tanh(r["score"]) for r in rows if r["reason"]==m]
            return (np.mean(values)+math.sqrt(2*math.log(1+len(rows))/len(values))) if values else math.inf
        parents=[specs[r["uid"]] for r in sorted(rows,key=lambda r:-r["score"])[:8]]
        tried=[specs[r["uid"]] for r in rows]
        candidates=[specs[k] for k in pool[:128]]
        if candidates:
            acquisition=bayesian_ucb([self.vector(s) for s in tried],[r["score"] for r in rows],
                                     [self.vector(s) for s in candidates])
            candidates=[candidates[i] for i in np.argsort(-acquisition)]
        picks=[]
        # Allocate extra slots by observed operator reward, never by validation results.
        schedule=list(methods) if len(rows)==10 else sorted(methods,key=priority,reverse=True)[:2]*2
        for method in schedule:
            if len(picks)>=limit:
                break
            for _ in range(12):
                if method=="bayesian":
                    if not candidates: break
                    s=candidates.pop(0)
                else:
                    s=mutate(rng.choice(parents),rng.choice(parents),rng,method)
                try:
                    if self.similar(s,tried):
                        self.skipped+=1
                        continue
                except ValueError as exc:
                    if "No usable history" not in str(exc):
                        raise
                    self.skipped+=1
                    continue
                picks.append((s,method))
                tried.append(s)
                break
        return picks
