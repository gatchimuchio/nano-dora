# SPDX-License-Identifier: Apache-2.0
"""Finite grounded STRIPS-style planning, closed-world states and action effects."""
import re,heapq
from fractions import Fraction
from mmlu_model_support import clean
from mmlu_r35n_logic_support import NAME,names
SET=r"\{[^{}]*\}"
NUM=r"\d{1,10}(?:/\d{1,10}|\.\d{1,10})?"
def read(q):
    m=re.fullmatch(rf"planning problem: atoms=({SET}); initial=({SET}); goal=({SET}); goal absent=({SET}); actions: (.+)\. (.+)",clean(q))
    if not m:return None
    ns=names(m[1]);start,pos,neg=map(names,m.groups()[1:4])
    if not 1<=len(ns)<=12 or not (start|pos|neg)<=ns or pos&neg:raise ValueError("state/goal")
    actions={}
    for row in m[5].split(";"):
        a=re.fullmatch(rf"\s*({NAME})\(pre=({SET}),\s*absent=({SET}),\s*add=({SET}),\s*delete=({SET}),\s*cost=({NUM})\)\s*",row)
        if not a or a[1] in actions:raise ValueError("action")
        pre,absent,add,delete=map(names,a.groups()[1:5]);c=Fraction(a[6])
        if not (pre|absent|add|delete)<=ns or pre&absent or add&delete or c<=0:raise ValueError("action conditions")
        actions[a[1]]=(pre,absent,add,delete,c)
    if not 1<=len(actions)<=32:raise ValueError("action count")
    return ns,start,pos,neg,actions,m[6]
def goal(state,pos,neg):return pos<=state and not neg&state
def apply(state,action):
    pre,absent,add,delete,c=action
    if pre<=state and not absent&state:return (state-delete)|add
    return None
def search(start,actions,*,weighted=False,omit=()):
    """Strictly positive costs ensure acyclic optimal predecessor graph."""
    d={start:Fraction(0)};counts={start:1};first={start:set()};serial=0;q=[(Fraction(0),0,start)]
    while q:
        cost,_,s=heapq.heappop(q)
        if d[s]!=cost:continue
        for name,a in actions.items():
            if name in omit:continue
            t=apply(s,a)
            if t is None:continue
            v=cost+(a[-1] if weighted else 1)
            f={name} if s==start else first[s]
            if t not in d or v<d[t]:
                d[t]=v;counts[t]=counts[s];first[t]=set(f);serial+=1;heapq.heappush(q,(v,serial,t))
            elif v==d[t]:
                counts[t]+=counts[s];first[t].update(f)
    return d,counts,first
def optimal(start,pos,neg,actions,weighted=False,omit=()):
    d,n,f=search(start,actions,weighted=weighted,omit=omit);hits=[s for s in d if goal(s,pos,neg)]
    if not hits:return None
    v=min(d[s] for s in hits);ends=[s for s in hits if d[s]==v]
    return v,sum(n[s] for s in ends),set().union(*(f[s] for s in ends))
def execution(start,actions,raw):
    st=start;cost=Fraction(0)
    seq=tuple(x.strip() for x in raw.split(","))
    if len(seq)>100 or not all(x in actions for x in seq):raise ValueError("unknown action")
    for n in seq:
        st=apply(st,actions[n])
        if st is None:return None
        cost+=actions[n][-1]
    return st,cost,len(seq)
