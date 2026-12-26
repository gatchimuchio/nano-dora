# SPDX-License-Identifier: Apache-2.0
"""Directed integer or rational capacity max-flow and min-cut."""
from collections import deque
from mmlu_r30q_support import *

def flow(c,s,t,what):
    n=len(c);s=integer(s,0,n-1);t=integer(t,0,n-1)
    if n<2 or n>16 or s==t or any(len(r)!=n for r in c) or any(x<0 for r in c for x in r) or any(c[i][i] for i in range(n)):raise ValueError("invalid capacity graph")
    residual=[list(row) for row in c]
    value=F(0)
    while True:
        prev={s:None};q=deque([s])
        while q:
            u=q.popleft()
            for v in range(n):
                if residual[u][v]>0 and v not in prev:
                    prev[v]=u;q.append(v)
        if t not in prev:
            if what=="flow":return value
            return tuple(F(i) for i in sorted(prev))
        u=t;path=[]
        while prev[u] is not None:
            p=prev[u];path.append((p,u));u=p
        delta=min(residual[u][v] for u,v in path)
        value+=delta
        for u,v in path:residual[u][v]-=delta;residual[v][u]+=delta

MODELS=(
 Model(r"directed capacity network with zero-based vertices|maximum flow network with zero-based vertices",{"c":mat("capacity matrix"),"s":scalar("source vertex"),"t":scalar("sink vertex")},{
 r"maximum flow value|maximum flow|minimum cut capacity":out("maxflow_value","Edmonds-Karp shortest augmenting paths in the directed residual network",lambda **v:flow(**v,what="flow")),
 r"reachable vertices from source in the final residual graph":out("maxflow_reachable","augment to maximal flow, then traverse positive residual arcs",lambda **v:flow(**v,what="cut"),kind="vector")}),
)
def infer(question,choices):return infer_models(question,choices,MODELS)
