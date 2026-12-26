# SPDX-License-Identifier: Apache-2.0
"""Bellman-Ford relaxation, rejecting unreachable target and reachable negative cycles."""
from mmlu_r34q_support import *
def calc(n,E,s,t):
    n=integer(n,2,100);s=integer(s,1,n);t=integer(t,1,n)
    scalar_grid(E)
    if len(E[0])!=3:raise ValueError("edge list")
    edges=[(integer(a,1,n),integer(b,1,n),w) for a,b,w in E]
    d={s:F(0)}
    for _ in range(n-1):
        changed=False
        for u,v,w in edges:
            if u in d and (v not in d or d[u]+w<d[v]):d[v]=bounded(d[u]+w);changed=True
        if not changed:break
    if any(u in d and (v not in d or d[u]+w<d[v]) for u,v,w in edges) or t not in d:raise ValueError("no finite target minimum")
    return d[t],len(d),n-len(d),max(d.values()),min(d.values())
MODELS=(model('finite directed weighted edge list graph with one based vertex ids and no reachable negative cycle',{'n':scalar('vertex count'),'E':mat('source target weight rows'),'s':scalar('source vertex id'),'t':scalar('target vertex id')},'bellman_ford_shortest','Bellman-Ford relaxation, rejecting unreachable target and reachable negative cycles.',calc,
(('shortest distance to target', 'number', False), ('reachable vertex count including source', 'number', False), ('unreachable vertex count', 'number', False), ('largest finite shortest distance from source', 'number', False), ('smallest finite shortest distance from source', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
