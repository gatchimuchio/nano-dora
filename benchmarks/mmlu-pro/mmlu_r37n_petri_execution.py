# SPDX-License-Identifier: Apache-2.0
"""Exact named firing sequence."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"what is the final marking after firing ([a-z0-9_, ]+)",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    seq=tuple(x.strip() for x in m[1].split(","));d=dict(ts);v=ini
    if not seq or len(seq)>100 or not set(seq)<=set(d):return None
    for s in seq:
        v=fire(v,cap,d[s])
        if v is None:return None
    return vector_result("r37_petri_execution","ordered enabled firings maintain marking identity",v,choices)
