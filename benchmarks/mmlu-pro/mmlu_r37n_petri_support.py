# SPDX-License-Identifier: Apache-2.0
"""Finite capacity-constrained Petri-net transition system."""
import re,math
from collections import deque
from functools import lru_cache
from mmlu_model_support import clean,result,vector_result
from mmlu_r35n_logic_support import NAME,bind_bool,bind_text
from mmlu_r34n_constraints import guarded
def vector(s,n):
    a=s.strip().split(",")
    if len(a)!=n or any(not re.fullmatch(r"\s*\d{1,2}\s*",x) for x in a):raise ValueError("token vector")
    return tuple(map(int,a))
def read(q):
    m=re.fullmatch(r"capacity-constrained petri net: places=\(([^()]+)\); capacity=\(([^()]+)\); initial=\(([^()]+)\); transitions: (.+)\. (.+)",clean(q))
    if not m:return None
    ps=tuple(x.strip() for x in m[1].split(","));n=len(ps)
    if not 1<=n<=8 or len(set(ps))!=n or not all(re.fullmatch(NAME,x) for x in ps):raise ValueError("places")
    cap,ini=vector(m[2],n),vector(m[3],n)
    if any(x>y for x,y in zip(ini,cap)) or math.prod(x+1 for x in cap)>5000:raise ValueError("state-space budget")
    ts={}
    for row in m[4].split(";"):
        a=re.fullmatch(rf"\s*({NAME})\(pre=\(([^()]*)\),post=\(([^()]*)\)\)\s*",row)
        if not a or a[1] in ts:raise ValueError("transition")
        ts[a[1]]=vector(a[2],n),vector(a[3],n)
    if not 1<=len(ts)<=16:raise ValueError("transition count")
    return ps,cap,ini,tuple(ts.items()),m[5]
def fire(s,cap,trans):
    pre,post=trans
    if any(x<r for x,r in zip(s,pre)):return None
    v=tuple(x-a+b for x,a,b in zip(s,pre,post))
    return v if all(x<=c for x,c in zip(v,cap)) else None
@lru_cache(maxsize=16)
def graph(cap,ini,ts):
    dist={ini:0};adj={};todo=deque((ini,))
    while todo:
        s=todo.popleft();a=tuple((t,x) for t,desc in ts if (x:=fire(s,cap,desc)) is not None);adj[s]=a
        for _,x in a:
            if x not in dist:dist[x]=dist[s]+1;todo.append(x)
    return dist,adj
def predecessor_closure(adj,starts):
    rev={s:[] for s in adj}
    for s,a in adj.items():
        for _,x in a:rev[x].append(s)
    seen=set(starts);todo=list(seen)
    for s in todo:
        for x in rev[s]:
            if x not in seen:seen.add(x);todo.append(x)
    return seen
