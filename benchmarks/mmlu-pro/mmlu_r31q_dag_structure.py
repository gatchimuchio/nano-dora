# SPDX-License-Identifier: Apache-2.0
"""directed graph closure, sccs, and exact topological ordering count."""
from mmlu_r31q_support import *
def verify(a):
    n=len(a)
    if len(a[0])!=n or n>15 or any(x not in (0,1) for r in a for x in r):raise ValueError("binary square adjacency")
    return n
def closure(a):
    n=verify(a); reach=[[int(x or i==j) for j,x in enumerate(row)] for i,row in enumerate(a)]
    for k in range(n):
        for i in range(n):
            for j in range(n):reach[i][j]|=reach[i][k]&reach[k][j]
    return reach
def scc(a):
    r=closure(a);return sum(not any(r[i][j] and r[j][i] for j in range(i)) for i in range(len(r)))
def topo(a):
    n=verify(a);pred=[sum(1<<i for i in range(n) if a[i][j]) for j in range(n)]
    dp={0:1}
    for i in range(n):
        new={}
        for mask,count in dp.items():
            for j in range(n):
                if mask>>j&1 or pred[j]&~mask:continue
                u=mask|(1<<j);new[u]=new.get(u,0)+count
        dp=new
    return dp.get((1<<n)-1,0)
MODELS=(Model(r"directed graph with adjacency matrix row sending to column and vertices in supplied order",{"a":mat("binary adjacency matrix")},{
r"reflexive transitive closure matrix":out("directed_reflexive_closure","warshall reachability with identity included.",closure,"matrix"),
r"number of strongly connected components":out("directed_scc_count","count classes of mutual reachability.",scc),
r"number of valid topological vertex orders":out("topological_count","subset dp extending all predecessor-complete orderings.",topo)}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
