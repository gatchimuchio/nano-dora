# SPDX-License-Identifier: Apache-2.0
"""Transition liveness from every reachable marking."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"is transition ([a-z][a-z0-9_]*) live",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    if m[1] not in dict(ts):return None
    enabled={s for s,a in adj.items() if any(t==m[1] for t,_ in a)}
    return bind_bool(choices,len(predecessor_closure(adj,enabled))==len(dist),"r37_petri_liveness","every reachable marking can lead to enabling transition")
