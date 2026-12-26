# SPDX-License-Identifier: Apache-2.0
"""Directed acyclic graph parsing and d-separation by ancestral moralization."""
import re
from mmlu_model_support import clean
N=r"[a-z][a-z0-9_]{0,15}"
def names(raw):
    if raw.strip()=="{}":return set()
    raw=raw.strip().strip("{}");xs=tuple(x.strip() for x in raw.split(","))
    if not xs or len(xs)!=len(set(xs)) or not all(re.fullmatch(N,x) for x in xs):raise ValueError("invalid names")
    return set(xs)
def read(q):
    m=re.fullmatch(r"causal dag\s*:\s*nodes\s*[:=]\s*(\{[^{}]+\})[;,]\s*edges\s*[:=]\s*(\{[^{}]*\})[.;]\s*(.+)",clean(q))
    if not m:return None
    ns=names(m[1]);es=set()
    if not 1<=len(ns)<=32:return None
    body=m[2][1:-1].strip()
    for row in body.split(",") if body else ():
        x=re.fullmatch(rf"\s*({N})\s*->\s*({N})\s*",row)
        if not x or not set(x.groups())<=ns or x[1]==x[2] or x.groups() in es:return None
        es.add(x.groups())
    todo=set(ns)
    while todo:
        roots={x for x in todo if not any(b==x and a in todo for a,b in es)}
        if not roots:return None
        todo-=roots
    return ns,es,m[3]
def reach(ns,es,start,reverse=False):
    seen=set(start)
    for _ in ns:
        nxt=seen|{(a if reverse else b) for a,b in es if (b if reverse else a) in seen}
        if nxt==seen:return seen
        seen=nxt
    return seen
def dsep(ns,es,x,y,z):
    if not x or not y or (x&y or x&z or y&z) or not (x|y|z)<=ns:raise ValueError("disjoint variables required")
    anc=reach(ns,es,x|y|z,True);und={frozenset((a,b)) for a,b in es if a in anc and b in anc}
    for n in anc:
        ps={a for a,b in es if b==n and a in anc}
        und.update(frozenset((a,b)) for a in ps for b in ps if a!=b)
    seen=set(x)
    for _ in ns:
        nxt=seen|set().union(*(e for e in und if e&seen and not e&z)) if und else seen
        if nxt==seen:break
        seen=nxt
    return not seen&y
