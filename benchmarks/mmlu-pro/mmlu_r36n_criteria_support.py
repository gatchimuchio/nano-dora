# SPDX-License-Identifier: Apache-2.0
"""Finite multicriteria evaluation with oriented exact rational measurements."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import NAME,bind_text,names
NUM=r"[-+]?\d{1,10}(?:/\d{1,10}|\.\d{1,10})?"
def read(q):
    m=re.fullmatch(r"decision alternatives: criteria=(\([^()]+\)); values: (.+?)\. (.+)",clean(q))
    if not m:return None
    cs={};order=[]
    for raw in m[1][1:-1].split(","):
        a=re.fullmatch(rf"\s*({NAME}):(max|min)\s*",raw)
        if not a or a[1] in cs:raise ValueError("criterion")
        cs[a[1]]=1 if a[2]=="max" else -1;order.append(a[1])
    if not 1<=len(cs)<=12:raise ValueError("criteria count")
    ds={}
    for row in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\(([^()]+)\)\s*",row)
        if not a or a[1] in ds:raise ValueError("alternative")
        vs=tuple(s.strip() for s in a[2].split(","))
        if len(vs)!=len(cs) or not all(re.fullmatch(NUM,x) for x in vs):raise ValueError("measurements")
        ds[a[1]]=tuple(F(v) for v in vs)
    if not 2<=len(ds)<=40:raise ValueError("alternative count")
    return tuple(order),tuple(cs[k] for k in order),ds,m[3]
def oriented(dirs,ds):return {a:tuple(s*x for s,x in zip(dirs,vs)) for a,vs in ds.items()}
def normalized(dirs,ds):
    z=oriented(dirs,ds);lo=[min(c) for c in zip(*z.values())];hi=[max(c) for c in zip(*z.values())]
    if any(a==b for a,b in zip(lo,hi)):raise ValueError("constant criterion range")
    return {k:tuple((x-a)/(b-a) for x,a,b in zip(v,lo,hi)) for k,v in z.items()}
def weights(raw,n):
    vs=tuple(x.strip() for x in raw.split(","))
    if len(vs)!=n or not all(re.fullmatch(NUM,x) for x in vs):raise ValueError("weights")
    w=tuple(F(x) for x in vs)
    if any(x<0 for x in w) or sum(w)!=1:raise ValueError("normalized nonnegative weights")
    return w
def winner(choices,sc,rule,trace,high=True):
    if not sc:return None
    v=(max if high else min)(sc.values());ws={a for a,x in sc.items() if x==v}
    if len(ws)==1:return bind_text(choices,ws|{"alternative "+a for a in ws},rule,trace)
    return None
def dominates(a,b):return all(x>=y for x,y in zip(a,b)) and any(x>y for x,y in zip(a,b))
