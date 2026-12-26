# SPDX-License-Identifier: Apache-2.0
"""Unweighted connected undirected graph structural centrality from all shortest paths."""
from mmlu_r33q_support import *
def calc(m):
    a=graph(m,True);n=len(a)
    if n<2:raise ValueError("graph size")
    deg=tuple(map(len,a));rows=[]
    for s in range(n):
        d={s:0};todo=[s]
        for u in todo:
            for v in a[u]:
                if v not in d:d[v]=d[u]+1;todo.append(v)
        if len(d)!=n:raise ValueError("connected graph required")
        rows.append(tuple(d[i] for i in range(n)))
    ec=tuple(max(r) for r in rows)
    return deg,tuple(F(n-1,sum(r)) for r in rows),F(sum(deg),n*(n-1)),ec,max(ec),min(ec)
MODELS=(model('connected undirected simple unweighted social network graph for distance centrality measures',{"m":mat("adjacency matrix")},'social_graph_distance','Unweighted connected undirected graph structural centrality from all shortest paths.',calc,
(('raw degree vector', 'vector', False), ('normalized closeness centrality vector', 'vector', False), ('undirected edge density', 'number', False), ('vertex eccentricity vector', 'vector', False), ('graph diameter', 'number', False), ('graph radius', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
