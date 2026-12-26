# SPDX-License-Identifier: Apache-2.0
"""Existence/count of reachable deadlocks."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"(?:is a deadlock reachable|how many reachable deadlocks exist)",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    n=sum(not a for a in adj.values())
    return bind_bool(choices,bool(n),"r37_petri_deadlock","reachable marking without enabled transition") if t.startswith("is") else result("r37_petri_deadlock_count","reachable markings with no enabled transitions",n,choices)
