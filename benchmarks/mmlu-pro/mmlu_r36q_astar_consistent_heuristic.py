# SPDX-License-Identifier: Apache-2.0
"""Check consistency and run A-star to first goal settlement, with explicit deterministic tie handling."""
from mmlu_r36q_support import *
def calc(A,h,s,t):
    square(A);n=len(A);s=integer(s,0,n-1);t=integer(t,0,n-1)
    if len(h)!=n or h[t]!=0 or any(x<0 for x in h) or any(A[i][i] for i in range(n)):raise ValueError("heuristic or graph")
    if any(w<0 or (w and h[i]>w+h[j]) for i,row in enumerate(A) for j,w in enumerate(row)):raise ValueError("consistency")
    d={s:F(0)};prev={};done=[]
    while set(d)-set(done):
        u=min(set(d)-set(done),key=lambda i:(d[i]+h[i],i));done.append(u)
        if u==t:break
        for v,w in enumerate(A[u]):
            if w and v not in done and (v not in d or d[u]+w<d[v]):d[v]=d[u]+w;prev[v]=u
    if t not in done:raise ValueError("unreachable goal")
    path=[t]
    while path[-1]!=s:path.append(prev[path[-1]])
    return d[t],tuple(done),tuple(reversed(path)),len(done)
MODELS=(model('astar graph search with positive edge weights and monotone heuristic with lower index tie breaking',{'A':mat('edge weight matrix zero for absent edge'),'h':vec('heuristic vector'),'s':scalar('source vertex zero based index'),'t':scalar('goal vertex zero based index')},'astar_consistent_heuristic','Check consistency and run A-star to first goal settlement, with explicit deterministic tie handling.',calc,
(('goal path weight', 'number', False), ('settlement order vector', 'vector', False), ('retraced least cost path vector', 'vector', False), ('settled vertex count including goal', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
