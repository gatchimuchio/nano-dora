# SPDX-License-Identifier: Apache-2.0
"""Accumulate fraction of equal shortest paths through each interior vertex for unordered source-target pairs."""
from mmlu_r36q_support import *
def calc(A):
    a=graph(A,True);n=len(a)
    if n<3:raise ValueError("three or more vertices")
    out=[F(0)]*n
    for s in range(n):
        d=[-1]*n;d[s]=0;cnt=[0]*n;cnt[s]=1;seq=[s];pred=[[] for _ in a]
        for u in seq:
            for v in a[u]:
                if d[v]<0:d[v]=d[u]+1;seq.append(v)
                if d[v]==d[u]+1:cnt[v]+=cnt[u];pred[v].append(u)
        if len(seq)!=n:raise ValueError("connected graph")
        dep=[F(0)]*n
        for v in reversed(seq):
            for u in pred[v]:dep[u]+=F(cnt[u],cnt[v])*(1+dep[v])
            if v!=s:out[v]+=dep[v]/2
    return tuple(out),tuple(z/F((n-1)*(n-2),2) for z in out),sum(out)
MODELS=(model('connected undirected unweighted graph with fractional internal shortest path betweenness',{'A':mat('symmetric loopless adjacency matrix')},'all_pairs_betweenness_undirected','Accumulate fraction of equal shortest paths through each interior vertex for unordered source-target pairs.',calc,
(('raw betweenness per vertex vector', 'vector', False), ('normalized betweenness per vertex vector', 'vector', False), ('total raw betweenness', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
