# SPDX-License-Identifier: Apache-2.0
"""Enumerate vertex subsets for clique and independent set maxima; complement yields cover."""
from mmlu_r35q_support import *
def calc(A):
    g=graph(A,True);n=len(g)
    if not 1<=n<=16:raise ValueError("subset budget")
    w=a=0;wc=ac=0
    for k in range(n+1):
        for S in combinations(range(n),k):
            if all(j in g[i] for i,j in combinations(S,2)):
                if k>w:w=k;wc=0
                wc+=1
            if all(j not in g[i] for i,j in combinations(S,2)):
                if k>a:a=k;ac=0
                ac+=1
    return w,a,n-a,wc,ac
MODELS=(model('small simple undirected graph exact clique independent and vertex cover optimization',{'A':mat('binary symmetric adjacency matrix')},'exact_clique_cover','Enumerate vertex subsets for clique and independent set maxima; complement yields cover.',calc,
(('maximum clique cardinality', 'number', False), ('maximum independent set cardinality', 'number', False), ('minimum vertex cover cardinality', 'number', False), ('number of maximum cliques', 'number', False), ('number of maximum independent sets', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
