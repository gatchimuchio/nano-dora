# SPDX-License-Identifier: Apache-2.0
"""Exact finite marking reachability."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"is marking \(([^()]+)\) reachable",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    v=vector(m[1],len(ps))
    if any(x>y for x,y in zip(v,cap)):return None
    return bind_bool(choices,v in dist,"r37_petri_reachability","reachable finite marking graph")
