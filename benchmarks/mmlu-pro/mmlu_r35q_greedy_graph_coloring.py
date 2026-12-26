# SPDX-License-Identifier: Apache-2.0
"""Assign smallest unused neighbor color in supplied order and count color usage."""
from mmlu_r35q_support import *
def calc(A,o):
    g=graph(A,True);n=len(g);o=ints(o,1,n)
    if sorted(o)!=list(range(1,n+1)):raise ValueError("vertex permutation")
    c=[0]*n
    for i in o:
        i-=1;used={c[j] for j in g[i]};k=1
        while k in used:k+=1
        c[i]=k
    return tuple(c),max(c),sum(x==1 for x in c),len([1 for i in range(n) for j in g[i] if j<i])
MODELS=(model('simple undirected graph greedy coloring with explicit vertex visitation permutation',{'A':mat('binary symmetric adjacency matrix'),'o':vec('visitation order one based')},'greedy_graph_coloring','Assign smallest unused neighbor color in supplied order and count color usage.',calc,
(('assigned color labels in vertex order', 'vector', False), ('number of colors used', 'number', False), ('number of vertices with first color', 'number', False), ('undirected edge count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
