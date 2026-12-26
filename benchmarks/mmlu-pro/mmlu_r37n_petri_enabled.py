# SPDX-License-Identifier: Apache-2.0
"""Enabled transition test at stated marking."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"is transition ([a-z][a-z0-9_]*) enabled at marking \(([^()]+)\)",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    v=vector(m[2],len(ps));d=dict(ts)
    if m[1] not in d or any(x>y for x,y in zip(v,cap)):return None
    return bind_bool(choices,fire(v,cap,d[m[1]]) is not None,"r37_petri_enabled","pre tokens and post-capacity constraints")
