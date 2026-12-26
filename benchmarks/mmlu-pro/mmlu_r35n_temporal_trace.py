# SPDX-License-Identifier: Apache-2.0
"""Finite linear temporal semantics with strong next and explicit trace boundary."""
import re
from functools import lru_cache
from mmlu_model_support import clean
from mmlu_r35n_logic_support import valuation,boolean
OPS={"next":1,"weak_next":1,"always":1,"eventually":1,"until":2,"weak_until":2,
     "previous":1,"once":1,"historically":1,"since":2}
def indices(raw):
    body=raw.strip()[1:-1].strip()
    if not body:return frozenset()
    xs=tuple(x.strip() for x in body.split(","))
    if not all(re.fullmatch(r"0|[1-9][0-9]?",x) for x in xs) or len(xs)!=len(set(xs)):raise ValueError("indices")
    return frozenset(map(int,xs))
def read(q):
    m=re.fullmatch(r"finite temporal trace\s*:\s*positions\s*=\s*(\d{1,2})\s*;\s*valuation\s*:\s*(.+)\.\s*(.+)",clean(q))
    if not m or not 1<=int(m[1])<=64:return None
    n=int(m[1]);return n,valuation(m[2],set(range(n)),indices),m[3]
def evaluator(n,vs):
    @lru_cache(maxsize=12000)
    def run(t,k):
        op=t[0]
        if op=="constant":return t[1]
        if op=="atom":return k in vs[t[1]]
        if op=="next":return k+1<n and run(t[1],k+1)
        if op=="weak_next":return k+1==n or run(t[1],k+1)
        if op=="previous":return k>0 and run(t[1],k-1)
        if op=="always":return all(run(t[1],i) for i in range(k,n))
        if op=="eventually":return any(run(t[1],i) for i in range(k,n))
        if op=="historically":return all(run(t[1],i) for i in range(k+1))
        if op=="once":return any(run(t[1],i) for i in range(k+1))
        if op in ("until","weak_until"):
            for i in range(k,n):
                if run(t[2],i):return True
                if not run(t[1],i):return False
            return op=="weak_until"
        if op=="since":
            for i in range(k,-1,-1):
                if run(t[2],i):return True
                if not run(t[1],i):return False
            return False
        return boolean(op,tuple(run(x,k) for x in t[1:]))
    return run
