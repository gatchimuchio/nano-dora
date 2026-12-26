# SPDX-License-Identifier: Apache-2.0
"""Breadth first search propagates exact distance and shortest-path counts."""
from mmlu_r35q_support import *
def calc(A,s,t):
    g=graph(A,True);n=len(g);s=integer(s,1,n)-1;t=integer(t,1,n)-1
    d=[None]*n;w=[0]*n;d[s]=0;w[s]=1;q=[s]
    for i in q:
        for j in g[i]:
            if d[j] is None:d[j]=d[i]+1;q.append(j)
            if d[j]==d[i]+1:w[j]+=w[i]
    if d[t] is None:raise ValueError("target unreachable")
    return d[t],w[t],len(q),sum(d[i] for i in q),max(d[i] for i in q)
MODELS=(model('simple undirected unweighted network shortest path multiplicity from designated source',{'A':mat('binary symmetric adjacency matrix'),'s':scalar('source vertex one based'),'t':scalar('target vertex one based')},'unweighted_shortest_multiplicity','Breadth first search propagates exact distance and shortest-path counts.',calc,
(('target graph distance', 'number', False), ('number of shortest paths to target', 'number', False), ('source reachable vertex count', 'number', False), ('sum of source reachable distances', 'number', False), ('source finite eccentricity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
