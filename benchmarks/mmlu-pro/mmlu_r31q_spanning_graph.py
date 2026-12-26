# SPDX-License-Identifier: Apache-2.0
"""Matrix tree theorem, minimum spanning trees and graph connectivity."""
from mmlu_r31q_support import *
from mmlu_finite_models import determinant

def undirected(a,weighted):
    n=len(a)
    if not 1<=n<=18 or any(len(row)!=n for row in a) or a!=tuple(zip(*a)):raise ValueError("symmetric square matrix")
    if any(a[i][i] or any(x<0 or (not weighted and x.denominator!=1) for x in row) for i,row in enumerate(a)):raise ValueError("nonnegative loopless graph")
    return n

def trees(a):
    n=undirected(a,False)
    if n==1:return 1
    l=tuple(tuple(sum(row) if i==j else -row[j] for j in range(n-1)) for i,row in enumerate(a[:-1]))
    return determinant(l)

def partition(a,weighted):
    n=undirected(a,weighted);p=list(range(n))
    def root(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    total=F(0);count=0
    for w,i,j in sorted((a[i][j],i,j) for i in range(n) for j in range(i) if a[i][j]):
        u,v=root(i),root(j)
        if u!=v:p[u]=v;count+=1;total+=w
    return n-count,total
def minimum(a):
    c,w=partition(a,True)
    if c!=1:raise ValueError("no spanning tree in disconnected graph")
    return w
MODELS=(
 Model(r"loopless undirected multigraph given by adjacency multiplicities",{"a":mat("adjacency multiplicity matrix|adjacency matrix")},{
 r"number of spanning trees|spanning tree count":out("kirchhoff_tree_count","determinant of Laplacian principal cofactor",trees),
 r"number of connected components":out("undirected_component_count","union of endpoints of all nonzero adjacency entries",lambda a:partition(a,False)[0])}),
 Model(r"undirected positive weighted graph with zero meaning absent edge",{"a":mat("weight matrix|weighted adjacency matrix")},{
 r"minimum spanning tree weight|minimum total spanning cost":out("kruskal_mst_weight","sort edges and greedily join distinct components",minimum),
 r"minimum spanning forest weight":out("kruskal_forest_weight","Kruskal spanning forest across all components",lambda a:partition(a,True)[1])})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
