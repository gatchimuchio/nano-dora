# SPDX-License-Identifier: Apache-2.0
"""Compute remaining resource needs and repeatedly finish feasible processes with explicit tie rule."""
from mmlu_r35q_support import *
def calc(A,M,v):
    scalar_grid(A);scalar_grid(M);n=len(A);m=len(v)
    if len(M)!=n or len(A[0])!=m or len(M[0])!=m:raise ValueError("shape")
    A=tuple(ints(r) for r in A);M=tuple(ints(r) for r in M);v=ints(v)
    N=tuple(tuple(y-x for x,y in zip(a,b)) for a,b in zip(A,M))
    if any(x<0 for r in N for x in r):raise ValueError("allocation exceeds demand")
    w=list(v);order=[]
    while len(order)<n:
        feas=next((i for i,r in enumerate(N) if i+1 not in order and all(a<=b for a,b in zip(r,w))),None)
        if feas is None:break
        order.append(feas+1);w=[a+b for a,b in zip(w,A[feas])]
    return N,len(order),tuple(w),"safe" if len(order)==n else "unsafe"
MODELS=(model('banker resource allocation safety algorithm with work vector and lowest index feasible process',{'A':mat('allocation resource matrix'),'M':mat('maximum demand matrix'),'v':vec('available resource vector')},'bankers_resource_safety','Compute remaining resource needs and repeatedly finish feasible processes with explicit tie rule.',calc,
(('remaining need matrix', 'matrix', False), ('number of processes able to finish', 'number', False), ('final work vector', 'vector', False), ('resource state classification', 'label', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
