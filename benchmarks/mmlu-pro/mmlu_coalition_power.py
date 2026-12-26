# SPDX-License-Identifier: Apache-2.0
"""Weighted voting power from explicit quotas."""
from fractions import Fraction as F
from math import factorial
from itertools import combinations
import re
from mmlu_model_support import clean,result
NAME=r"[a-z][a-z0-9_-]{0,23}"
def _weights(raw):
    d={}
    for s in raw.split(","):
        m=re.fullmatch(rf"\s*({NAME})\s*=\s*(\d{{1,8}})\s*",s)
        if not m or m[1] in d or int(m[2])<=0:raise ValueError("weight")
        d[m[1]]=int(m[2])
    if not 2<=len(d)<=16:raise ValueError("coalition budget")
    return d
def powers(weights,quota):
    if not 0<quota<=sum(weights.values()):raise ValueError("quota")
    n=len(weights);banzhaf={x:0 for x in weights};shapley={x:F(0) for x in weights}
    dummies=set(weights);veto={x for x in weights if sum(weights.values())-weights[x]<quota}
    winning_count=0
    for k in range(1,n+1):
        for coalition in combinations(weights,k):
            s=sum(weights[x] for x in coalition)
            if s<quota:continue
            winning_count+=1
            for x in coalition:
                if s-weights[x]<quota:
                    dummies.discard(x);banzhaf[x]+=1
                    shapley[x]+=F(factorial(k-1)*factorial(n-k),factorial(n))
    norm=sum(banzhaf.values())
    if norm<=0:raise ValueError("no critical voter")
    return winning_count,banzhaf,{x:F(v,norm) for x,v in banzhaf.items()},shapley,dummies,veto
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:weighted voting game|weighted voting system)\s*:\s*quota\s*=\s*(\d{1,8})[;,]\s*weights\s*[:=]\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    try:
        quota=int(m[1]);d=_weights(m[2]);t=m[3]
        n,b,bn,si,dm,vt=powers(d,quota)
        trace="enumerate all winning coalitions against explicit inclusive quota; count critical voters and weight pivots by permutation multiplicities"
        p=re.fullmatch(rf"(?:calculate|what is|find) (?:the )?(normalized banzhaf (?:power )?index|banzhaf swing count|shapley-shubik (?:power )?index) (?:of|for) ({NAME})",t)
        if p and p[2] in d:
            task,name=p.groups()
            v=b[name] if task=="banzhaf swing count" else bn[name] if task.startswith("normalized") else si[name]
            return result("coalition_voting_power",trace,v,choices,"number" if task=="banzhaf swing count" else "rate",approximate=True,units=("swings",) if task=="banzhaf swing count" else ())
        if t in ("how many winning coalitions are there","what is the number of winning coalitions"):
            return result("coalition_winning_count",trace,n,choices,units=("coalitions",))
        if t in ("which voter is a dummy","which voter has veto power","which voter has the most normalized banzhaf power","which voter has the most shapley-shubik power"):
            if "dummy" in t:xs=dm
            elif "veto" in t:xs=vt
            else:
                vals=bn if "banzhaf" in t else si
                xs={x for x,v in vals.items() if v==max(vals.values())}
            if len(xs)!=1:return None
            name=next(iter(xs));hits=[i for i,c in enumerate(choices) if clean(c).removeprefix("voter ")==name]
            return (hits[0],"coalition_voter_role",trace,name) if len(hits)==1 else None
    except (ValueError,KeyError,OverflowError):return None
