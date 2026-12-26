# SPDX-License-Identifier: Apache-2.0
"""Weighted token-conservation invariant."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"is weight vector \(([^()]+)\) a place invariant",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    ws=vector(m[1],len(ps))
    if not any(ws):return None
    v=all(sum(w*(b-a) for w,a,b in zip(ws,pre,post))==0 for _,(pre,post) in ts)
    return bind_bool(choices,v,"r37_petri_invariant","weight dot each transition incidence column equals zero")
