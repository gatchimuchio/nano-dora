# SPDX-License-Identifier: Apache-2.0
"""Topologically propagate exact path counts and min/max length over positive multiplicity arcs."""
from mmlu_r37q_support import *
def calc(A,s,t):
    square(A);nn=len(A);A=tuple(ints(row,0,10000) for row in A);s=integer(s,0,nn-1);t=integer(t,0,nn-1)
    if s==t or any(A[i][i] for i in range(nn)):raise ValueError("distinct vertices and loopless DAG")
    d=[sum(bool(A[j][i]) for j in range(nn)) for i in range(nn)];queue=[i for i,x in enumerate(d) if not x];top=[]
    while queue:
        x=queue.pop();top.append(x)
        for j,w in enumerate(A[x]):
            if w:
                d[j]-=1
                if d[j]==0:queue.append(j)
    if len(top)!=nn:raise ValueError("cycle")
    c=[0]*nn;lo=[nn]*nn;hi=[-1]*nn;c[s]=1;lo[s]=hi[s]=0
    for i in top:
        for j,w in enumerate(A[i]):
            if w and c[i]:
                c[j]+=c[i]*w;lo[j]=min(lo[j],lo[i]+1);hi[j]=max(hi[j],hi[i]+1)
    if not c[t]:raise ValueError("unreachable")
    return c[t],lo[t],hi[t],sum(x>0 for x in c)
MODELS=(model('finite directed acyclic graph with nonnegative edge multiplicities',{'A':mat('edge multiplicity matrix'),'s':scalar('zero based source vertex'),'t':scalar('zero based destination vertex')},'weighted_directed_path_counts','Topologically propagate exact path counts and min/max length over positive multiplicity arcs.',calc,(('multiplicity weighted path count', 'number', False), ('shortest path edge count', 'number', False), ('longest path edge count', 'number', False), ('reachable vertex count including source', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
