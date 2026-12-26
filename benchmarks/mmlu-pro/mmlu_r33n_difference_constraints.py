# SPDX-License-Identifier: Apache-2.0
"""Exact real difference constraints, including strict bound semantics."""
from fractions import Fraction as F
import re
from mmlu_model_support import NUM,number,clean
NAME=r"[a-z][a-z0-9_]{0,20}"
def parse(s):
    s=clean(s);m=re.fullmatch(rf"({NAME})\s*-\s*({NAME})\s*(<=|>=|<|>|=|≤|≥)\s*({NUM})",s)
    if m:
        a,b,op,v=m.groups();v=number(v)
        if op=="=":return ((a,b,v,False),(b,a,-v,False))
        if op in (">",">=","≥"):return ((b,a,-v,op==">"),)
        return ((a,b,v,op=="<"),)
    m=re.fullmatch(rf"({NAME}) is (at most|at least|exactly|more than|less than) ({NUM}) (?:units? )?(greater than|larger than|higher than|less than|smaller than|lower than) ({NAME})",s)
    if m:
        a,op,v,d,b=m.groups();v=number(v)
        if v<0:return None
        if d in ("less than","smaller than","lower than"):a,b=b,a
        if op=="exactly":return ((a,b,v,False),(b,a,-v,False))
        return ((a,b,v,op=="less than"),) if op in ("at most","less than") else ((b,a,-v,op=="more than"),)
    return None
def tighter(a,b):
    return b is None or a[0]<b[0] or (a[0]==b[0] and a[1] and not b[1])
def closure(rows,names=None):
    ns=set(names or ())|{x for a,b,_,_ in rows for x in (a,b)}
    if not ns or len(ns)>32 or len(rows)>100:return None
    ds={(n,n):(F(0),False) for n in ns};ns=sorted(ns)
    for a,b,v,s in rows:
        if tighter((v,s),ds.get((a,b))):ds[a,b]=(v,s)
    for k in ns:
        for a in ns:
            x=ds.get((a,k))
            if x is None:continue
            for b in ns:
                y=ds.get((k,b))
                if y is None:continue
                v=(x[0]+y[0],x[1] or y[1])
                if tighter(v,ds.get((a,b))):ds[a,b]=v
        if any(tighter(ds[n,n],(F(0),False)) for n in ns):return None
    return ds
def premises(raw):
    rows=[]
    for s in re.split(r"\s*;\s*|\.\s+",raw):
        r=parse(s)
        if r is None:return None
        rows.extend(r)
    return tuple(rows) if rows else None
def entails(ds,row):
    a,b,v,s=row;known=ds.get((a,b))
    return known is not None and (known[0]<v or (known[0]==v and (not s or known[1])))
