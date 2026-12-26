# SPDX-License-Identifier: Apache-2.0
"""Finite total transition system; CTL operators by least/greatest fixed points."""
import re
from functools import lru_cache
from mmlu_model_support import clean
from mmlu_r35n_logic_support import names,edges,valuation,boolean
OPS={"ex":1,"ax":1,"ef":1,"af":1,"eg":1,"ag":1,"eu":2,"au":2}
def read(q):
    m=re.fullmatch(r"ctl transition system\s*:\s*states\s*=\s*(\{[^{}]+\})\s*;\s*transitions\s*=\s*(\{[^{}]+\})\s*;\s*valuation\s*:\s*(.+)\.\s*(.+)",clean(q))
    if not m:return None
    ns=names(m[1])
    if not 1<=len(ns)<=64:return None
    es=edges(m[2],ns);adj={w:frozenset(b for a,b in es if a==w) for w in ns}
    if any(not a for a in adj.values()):return None
    return ns,adj,valuation(m[3],ns),m[4]
def evaluator(ns,adj,vs):
    def pre(xs,universal):
        return frozenset(w for w in ns if (adj[w]<=xs if universal else bool(adj[w]&xs)))
    def fixed(step,start):
        x=start
        for _ in range(len(ns)+1):
            y=step(x)
            if y==x:return y
            x=y
        raise ValueError("fixed point")
    @lru_cache(maxsize=2048)
    def run(t):
        op=t[0]
        if op=="constant":return ns if t[1] else frozenset()
        if op=="atom":return vs[t[1]]
        if op in ("ex","ax"):return pre(run(t[1]),op=="ax")
        if op in ("ef","af"):
            b=run(t[1]);return fixed(lambda z:b|pre(z,op=="af"),frozenset())
        if op in ("eu","au"):
            a,b=run(t[1]),run(t[2]);return fixed(lambda z:b|(a&pre(z,op=="au")),frozenset())
        if op in ("eg","ag"):
            a=run(t[1]);return fixed(lambda z:a&pre(z,op=="ag"),ns)
        xs=tuple(run(a) for a in t[1:])
        return frozenset(w for w in ns if boolean(op,tuple(w in x for x in xs)))
    return run
