# SPDX-License-Identifier: Apache-2.0
"""Shortest number of transitions to marking."""
from mmlu_r37n_petri_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,cap,ini,ts,t=r
    m=re.fullmatch(r"what is the minimum number of firings to reach marking \(([^()]+)\)",t)
    if not m:return None
    dist,adj=graph(cap,ini,ts)
    v=vector(m[1],len(ps))
    if v not in dist:return None
    return result("r37_petri_distance","BFS first visit distance",dist[v],choices)
