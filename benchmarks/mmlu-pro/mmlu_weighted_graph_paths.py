# SPDX-License-Identifier: Apache-2.0
"""Shortest weighted walks, spanning trees and explicit graph invariants."""
from fractions import Fraction as F
from heapq import heappush,heappop
import re
from mmlu_extended_model_support import *

_TRIPLE=rf"\(\s*({ID})\s*,\s*({ID})\s*,\s*({NUM})\s*\)"
_E=rf"\(\s*{ID}\s*,\s*{ID}\s*,\s*{NUM}\s*\)"
_EDGESEQ=rf"\[\s*{_E}(?:\s*,\s*{_E})*\s*\]"

def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(rf"(?:weighted )?(directed|undirected) graph\s*(?:model)?\s*:\s*vertices\s*[:=]\s*({IDS})\s*;\s*edges?\s*\(from,\s*to,\s*weight\)\s*[:=]\s*({_EDGESEQ})\s*[.;]\s*{ASK}(.+)",q)
    if not m:return None
    try:
        directed=m[1]=="directed";vs=ids(m[2]);t=m[4]
        es=tuple((a,b,number(w)) for a,b,w in re.findall(_TRIPLE,m[3]))
        if not 1<=len(vs)<=100 or len(set(vs))!=len(vs) or len(es)>500:return None
        if any(a not in vs or b not in vs or a==b for a,b,w in es):return None
        keys=[(a,b) if directed else tuple(sorted((a,b))) for a,b,w in es]
        if len(set(keys))!=len(keys):return None
        if t in ("minimum spanning tree weight","maximum spanning tree weight","number of connected components","is the graph connected"):
            if directed:return None
            groups={v:v for v in vs}
            total=F(0);k=0
            def root(x):
                while groups[x]!=x:x=groups[x]
                return x
            for a,b,w in sorted(es,key=lambda e:e[2],reverse=t.startswith("maximum")):
                x,y=root(a),root(b)
                if x!=y:groups[x]=y;k+=1;total+=w
            if t.startswith(("minimum","maximum")):
                if k!=len(vs)-1:return None
                v=total
            elif t=="number of connected components":v=len(vs)-k
            else:return yes_no("weighted_graph_connectivity","union of all incident vertices; count distinct components",k==len(vs)-1,choices)
            return result("weighted_graph_kruskal","sort weighted edges, join distinct components without cycles",v,choices)
        if s:=re.fullmatch(rf"(?:shortest path (?:distance|weight)|minimum path cost) from ({ID}) to ({ID})",t):
            a,b=s.groups()
            if a not in vs or b not in vs or min(w for _,_,w in es)<0:return None
            adj={k:[] for k in vs}
            for u,v,w in es:
                adj[u].append((v,w))
                if not directed:adj[v].append((u,w))
            dist={a:F(0)};todo=[(F(0),a)]
            while todo:
                z,u=heappop(todo)
                if dist[u]!=z:continue
                if u==b:return result("weighted_graph_dijkstra","settle the minimum tentative distance and relax all outgoing edges",z,choices,approximate=False)
                for v,w in adj[u]:
                    n=z+w
                    if v not in dist or n<dist[v]:dist[v]=n;heappush(todo,(n,v))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError):return None
