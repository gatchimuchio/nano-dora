# SPDX-License-Identifier: Apache-2.0
"""Exact independent-link network reliability (not series/parallel approximation)."""
import re
from fractions import Fraction as F
from itertools import product
from mmlu_model_support import clean,result,NUM,number
from mmlu_r35n_logic_support import bind_bool
N=r"[a-z][a-z0-9_]{0,15}"

def read(q):
    p=re.fullmatch(r"(undirected|directed) independent link reliability network: nodes=\{([^{}]+)\}; links=\{([^{}]*)\}\. (.+)",clean(q))
    if p is None:return None
    ns=tuple(x.strip() for x in p[2].split(","))
    if not 2<=len(ns)<=15 or len(ns)!=len(set(ns)) or any(not re.fullmatch(N,x) for x in ns):raise ValueError("nodes")
    es=[];seen=set();undirected=p[1]=="undirected"
    for x in p[3].split(";") if p[3].strip() else ():
        m=re.fullmatch(rf"\s*({N})\s*->\s*({N})\s*=\s*({NUM})\s*(%)?\s*",x)
        if m is None or m[1] not in ns or m[2] not in ns or m[1]==m[2]:raise ValueError("edge")
        edge=tuple(sorted((m[1],m[2]))) if undirected else (m[1],m[2])
        prob=number(m[3])/100 if m[4] else number(m[3])
        if edge in seen or not 0<=prob<=1:raise ValueError("edge prob")
        seen.add(edge);es.append((*edge,prob))
    if len(es)>16:raise ValueError("edge budget")
    return ns,es,undirected,p[4]

def reaches(ns,es,undirected,a,b):
    g={v:set() for v in ns}
    for u,v in es:
        g[u].add(v)
        if undirected:g[v].add(u)
    done={a};stack=[a]
    while stack:
        for v in g[stack.pop()]-done:done.add(v);stack.append(v)
    return b in done

def success(ns,links,undir,a,b,forced=None):
    ans=F(0)
    rows=[(0,) if p==0 else (1,) if p==1 else (0,1) for _,_,p in links]
    if forced:
        index,active=forced
        rows[index]=(active,)
    for bits in product(*rows):
        weight=F(1);edges=[]
        for i,(on,(x,y,p)) in enumerate(zip(bits,links)):
            if forced is None or i!=forced[0]:weight*=p if on else 1-p
            if on:edges.append((x,y))
        if weight and reaches(ns,edges,undir,a,b):ans+=weight
    return ans

def infer(q,choices):
    try:
        r=read(q)
        if r is None:return None
        ns,links,undir,t=r
        tr="independent link-state enumeration with exact rational probability and graph reachability"
        if m:=re.fullmatch(rf"what is the (connection|disconnection) probability from ({N}) to ({N})",t):
            if not {m[2],m[3]}<=set(ns):return None
            a=success(ns,links,undir,m[2],m[3])
            return result("r38_network_"+m[1],tr,a if m[1]=="connection" else 1-a,choices,"rate")
        if m:=re.fullmatch(rf"what is the connection probability from ({N}) to ({N}) given link ({N})\s*->\s*({N}) is (working|failed)",t):
            if not {m[1],m[2]}<=set(ns):return None
            key=tuple(sorted((m[3],m[4]))) if undir else (m[3],m[4])
            idx=next((i for i,(u,v,p) in enumerate(links) if (u,v)==key),None)
            if idx is None:return None
            on=int(m[5]=="working");p=links[idx][2]
            if (p==0 and on) or (p==1 and not on):return None
            return result("r38_network_conditional",tr,success(ns,links,undir,m[1],m[2],(idx,on)),choices,"rate")
        if m:=re.fullmatch(rf"what is the reliability importance of link ({N})\s*->\s*({N}) for connection from ({N}) to ({N})",t):
            if not {m[3],m[4]}<=set(ns):return None
            key=tuple(sorted((m[1],m[2]))) if undir else (m[1],m[2])
            idx=next((i for i,(u,v,p) in enumerate(links) if (u,v)==key),None)
            if idx is None:return None
            a=success(ns,links,undir,m[3],m[4],(idx,1))-success(ns,links,undir,m[3],m[4],(idx,0))
            return result("r38_network_link_importance",tr,a,choices,"rate")
        if m:=re.fullmatch(rf"is connection from ({N}) to ({N}) guaranteed",t):
            if not {m[1],m[2]}<=set(ns):return None
            return bind_bool(choices,reaches(ns,[(x,y) for x,y,p in links if p==1],undir,m[1],m[2]),"r38_network_guarantee",tr)
    except (ValueError,ArithmeticError,TypeError):return None
