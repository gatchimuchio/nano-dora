# SPDX-License-Identifier: Apache-2.0
"""Deterministic complete-record models for R32 numerical inference."""
from mmlu_r31q_support import *
from mmlu_r31q_support import R31Output
from functools import reduce
from itertools import combinations,product
def out(law,trace,f,kind="number",units=(),approx=False):
    return R31Output("r32_"+law,trace,f,kind,tuple(units),approx)
def model(context,fields,law,trace,fn,outputs):
    # Each requested quantity is computed from observations alone.
    def select(index):
        def selected(**k):return fn(**k)[index]
        return selected
    return Model(context,fields,{
        q:out(law+"_"+str(i),trace,select(i),kind,approx=approx)
        for i,(q,kind,approx) in enumerate(outputs)})
def scalar_grid(m):
    if not m or len(m)>20 or not m[0] or len(m[0])>30 or any(len(r)!=len(m[0]) for r in m):
        raise ValueError("matrix shape")
def square(m):
    scalar_grid(m)
    if len(m)!=len(m[0]):raise ValueError("square matrix")
def ints(v,lo=0,hi=10**7):
    return tuple(integer(x,lo,hi) for x in v)
def mean(v):
    if not v:raise ValueError("empty vector")
    return sum(v)/len(v)
def sumsq(v):
    mu=mean(v)
    return sum((x-mu)**2 for x in v)
def samplevar(v):
    if len(v)<2:raise ValueError("sample variance")
    return sumsq(v)/(len(v)-1)
def cov(x,y,ddof=1):
    matching(x,y)
    if len(x)<=ddof:raise ValueError("covariance degrees of freedom")
    a,b=mean(x),mean(y)
    return sum((u-a)*(v-b) for u,v in zip(x,y))/(len(x)-ddof)
def solve_linear(A,b):
    square(A)
    n=len(A)
    if len(b)!=n:raise ValueError("linear system")
    m=[list(r)+[y] for r,y in zip(A,b)]
    for i in range(n):
        try:j=next(j for j in range(i,n) if m[j][i])
        except StopIteration:raise ValueError("singular system")
        m[i],m[j]=m[j],m[i]
        z=m[i][i];m[i]=[bounded(v/z) for v in m[i]]
        for j in range(n):
            if j!=i:
                z=m[j][i]
                m[j]=[bounded(v-z*w) for v,w in zip(m[j],m[i])]
    return tuple(r[-1] for r in m)
def matmul(A,B):
    scalar_grid(A);scalar_grid(B)
    if len(A[0])!=len(B):raise ValueError("matrix product")
    cols=tuple(zip(*B))
    return tuple(tuple(bounded(dot(r,c)) for c in cols) for r in A)
def graph(m,undirected=False):
    square(m)
    for i,r in enumerate(m):
        if r[i] or any(x not in (0,1) for x in r):raise ValueError("loopless simple adjacency")
        if undirected and any(m[i][j]!=m[j][i] for j in range(len(m))):raise ValueError("undirected symmetry")
    return tuple(tuple(j for j,x in enumerate(r) if x) for r in m)
def reachable(adj,i,blocked=None,edge=None):
    seen={i};pending=[i]
    while pending:
        u=pending.pop()
        for v in adj[u]:
            if v==blocked or edge==frozenset((u,v)) or v in seen:continue
            seen.add(v);pending.append(v)
    return seen
