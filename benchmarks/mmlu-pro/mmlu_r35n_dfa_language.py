# SPDX-License-Identifier: Apache-2.0
"""Complete deterministic finite transition tables and reachable states."""
import re
from mmlu_r35n_logic_support import NAME,names
from mmlu_model_support import clean
def read(raw):
    m=re.fullmatch(rf"states=(\{{[^{{}}]+\}}); alphabet=(\{{[^{{}}]+\}}); start=({NAME}); accepting=(\{{[^{{}}]*\}}); transitions=(\{{[^{{}}]+\}})",raw)
    if not m:return None
    ns,sy,start,acc=names(m[1]),names(m[2]),m[3],names(m[4])
    if not 1<=len(ns)<=40 or not 1<=len(sy)<=12 or not acc<=ns or start not in ns:raise ValueError("DFA declarations")
    d={}
    for row in re.findall(r"\(([^()]*)\)",m[5]):
        z=tuple(x.strip() for x in row.split(","))
        if len(z)!=3 or z[:2] in d or z[2] not in ns:raise ValueError("transition")
        d[z[:2]]=z[2]
    if not re.fullmatch(r"\{\s*\([^()]*\)(?:\s*,\s*\([^()]*\))*\s*\}",m[5]) or set(d)!={(a,s) for a in ns for s in sy}:raise ValueError("incomplete DFA")
    return ns,sy,start,acc,d
def one(q):
    m=re.fullmatch(r"complete dfa: (.+)\. (.+)",clean(q))
    if not m:return None
    d=read(m[1]);return (d,m[2]) if d else None
def reach(start,adj):
    todo=list(start);seen=set(todo)
    while todo:
        for t in adj[todo.pop()]:
            if t not in seen:seen.add(t);todo.append(t)
    return seen
def product_search(a,b,condition):
    from collections import deque
    _,sa,x,fa,da=a;_,sb,y,fb,db=b
    if sa!=sb:raise ValueError("different alphabets")
    q=deque([((x,y),0)]);seen={(x,y)}
    while q:
        (u,v),dist=q.popleft()
        if condition(u in fa,v in fb):return dist
        for s in sorted(sa):
            w=(da[u,s],db[v,s])
            if w not in seen:seen.add(w);q.append((w,dist+1))
    return None
