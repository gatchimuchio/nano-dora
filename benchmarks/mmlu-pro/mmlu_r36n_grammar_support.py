# SPDX-License-Identifier: Apache-2.0
"""Explicit bounded context-free grammar with case-preserved symbols."""
import re
from collections import defaultdict
N=r"[A-Z][A-Z0-9_]{0,7}"
T=r"[a-z][a-z0-9_]{0,7}"
def read(q,cnf=False):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(rf"(?:CNF grammar|context-free grammar): start=({N}); productions: (.+)\. (.+)",raw)
    if not m:return None
    if cnf and not raw.startswith("CNF grammar:"):return None
    s,ps,t=m.groups();rules=set();ns=set()
    for row in ps.split(";"):
        a=re.fullmatch(rf"\s*({N})\s*->\s*(.+)",row)
        if not a:raise ValueError("production")
        lhs=a[1];ns.add(lhs)
        for part in a[2].split("|"):
            if not part.strip():raise ValueError("missing production alternative")
            x=tuple(part.split()) if part.strip()!="epsilon" else ()
            if "epsilon" in x:raise ValueError("reserved empty-word token")
            if len(x)>10 or any(not re.fullmatch(rf"(?:{N}|{T})",z) for z in x):raise ValueError("symbols")
            if (lhs,x) in rules:raise ValueError("duplicate production")
            rules.add((lhs,x))
    if s not in ns or not 1<=len(ns)<=30 or len(rules)>120 or any(z[0].isupper() and z not in ns for _,xs in rules for z in xs):raise ValueError("undefined grammar")
    if cnf:
        for lhs,x in rules:
            if len(x)==1 and re.fullmatch(T,x[0]):continue
            if len(x)==2 and all(z in ns for z in x):continue
            if x==() and lhs==s and not any(s in z for _,z in rules):continue
            raise ValueError("not CNF")
    return s,ns,rules,t
def word(raw):
    if raw=="epsilon":return ()
    xs=tuple(raw.split())
    if not 1<=len(xs)<=24 or not all(re.fullmatch(T,x) and x!="epsilon" for x in xs):raise ValueError("word")
    return xs
def cyk(s,ns,rules,xs):
    n=len(xs)
    if not n:return {(0,0):{s:int((s,()) in rules)}}
    tab={};terms=defaultdict(set);pairs=defaultdict(set)
    for a,r in rules:
        if len(r)==1:terms[r[0]].add(a)
        elif len(r)==2:pairs[r].add(a)
    for i,x in enumerate(xs):tab[i,i+1]={a:1 for a in terms[x]}
    for k in range(2,n+1):
        for i in range(n-k+1):
            j=i+k;d=defaultdict(int)
            for p in range(i+1,j):
                for a,u in tab[i,p].items():
                    for b,v in tab[p,j].items():
                        for c in pairs[a,b]:d[c]+=u*v
            tab[i,j]=dict(d)
    return tab
def productive(ns,rules):
    good=set()
    while True:
        new=good|{a for a,x in rules if all(z not in ns or z in good for z in x)}
        if new==good:return good
        good=new
def reachable(s,ns,rules):
    yes={s}
    while True:
        new=yes|{z for a,x in rules if a in yes for z in x if z in ns}
        if new==yes:return yes
        yes=new
