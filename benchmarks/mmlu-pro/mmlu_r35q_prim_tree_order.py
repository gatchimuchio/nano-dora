# SPDX-License-Identifier: Apache-2.0
"""Grow a Prim tree with specified first endpoint then second endpoint tie ordering."""
from mmlu_r35q_support import *
def calc(A,s):
    sym_matrix(A);n=len(A);s=integer(s,1,n)-1
    if any(v<0 for r in A for v in r) or any(A[i][i] for i in range(n)):raise ValueError("positive loopless graph")
    S={s};order=[s+1];ws=[]
    while len(S)<n:
        E=[(A[i][j],i,j) for i in S for j in range(n) if j not in S and A[i][j]]
        if not E:raise ValueError("disconnected graph")
        w,i,j=min(E);S.add(j);order.append(j+1);ws.append(w)
    if not ws:raise ValueError("nontrivial graph")
    return tuple(order),tuple(ws),sum(ws),max(ws)
MODELS=(model('connected positive weighted undirected graph prim tree from fixed start and lexicographic ties',{'A':mat('symmetric weight matrix zero absent'),'s':scalar('starting vertex one based')},'prim_tree_order','Grow a Prim tree with specified first endpoint then second endpoint tie ordering.',calc,
(('vertex insertion order', 'vector', False), ('selected edge weights in order', 'vector', False), ('tree total edge weight', 'number', False), ('largest selected edge weight', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
