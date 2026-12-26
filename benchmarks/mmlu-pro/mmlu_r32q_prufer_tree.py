# SPDX-License-Identifier: Apache-2.0
"""Labeled trees via Prüfer sequence and degree count."""
from mmlu_r32q_support import *
import heapq
def decode(a):
    n=len(a)+2; a=ints(a,1,n)
    if n>100:raise ValueError("tree budget")
    deg=[1]*n
    for x in a:deg[x-1]+=1
    left=deg[:];heap=[i+1 for i,d in enumerate(deg) if d==1];heapq.heapify(heap)
    edges=[]
    for x in a:
        y=heapq.heappop(heap);edges.append(tuple(sorted((x,y))))
        left[y-1]-=1;left[x-1]-=1
        if left[x-1]==1:heapq.heappush(heap,x)
    edges.append(tuple(sorted((heapq.heappop(heap),heapq.heappop(heap)))))
    return tuple(deg),sum(x==1 for x in deg),max(deg),tuple(sorted(edges)),n-1
MODELS=(model(r"labeled tree from a prufer sequence on vertices numbered from one",{"a":vec("prufer sequence")},"prufer_decode","Leaf-removal decoding and occurrence degree relation.",decode,(
("degree vector","vector",False),("number of leaves","number",False),("maximum vertex degree","number",False),("sorted edge list matrix","matrix",False),("number of edges","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
