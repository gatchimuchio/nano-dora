# SPDX-License-Identifier: Apache-2.0
"""Articulation points, bridges and component structure in simple graphs."""
from mmlu_r32q_support import *
def cuts(A):
    adj=graph(A,True);n=len(adj)
    def comps(block=None,edge=None):
        seen=set();num=0
        for i in range(n):
            if i!=block and i not in seen:
                seen.update(reachable(adj,i,block,edge));num+=1
        return num
    base=comps()
    art=tuple(i+1 for i in range(n) if comps(i)>base)
    bridges=tuple((i,j) for i in range(n) for j in adj[i] if i<j and comps(edge=frozenset((i,j)))>base)
    return len(art),len(bridges),sum(len(r) for r in adj)//2-n+base,base,tuple(i+1 for i in range(n) if len(adj[i])==1)
MODELS=(model(r"loopless undirected simple graph for cut structure analysis",{"A":mat("adjacency matrix")},"cut_structure","Component counts under vertex/edge deletion; cycle rank m-n+c.",cuts,(
("number of articulation vertices","number",False),("number of bridges","number",False),("dimension of cycle space","number",False),("number of components","number",False),("degree one vertex list in increasing one-based order","vector",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
