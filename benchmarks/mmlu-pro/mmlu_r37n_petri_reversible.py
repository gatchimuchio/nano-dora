# SPDX-License-Identifier: Apache-2.0
"""Reversibility to initial marking."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"is the net reversible",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    return bind_bool(choices,len(predecessor_closure(adj,{ini}))==len(dist),"r37_petri_reversible","all reachable markings can return to initial marking")
