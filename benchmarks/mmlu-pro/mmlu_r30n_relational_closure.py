# SPDX-License-Identifier: Apache-2.0
"""Typed binary-relation algebra on explicitly supplied propositions."""
from collections import defaultdict
import re
from mmlu_model_support import clean
N=r"[a-z][a-z0-9-]{0,30}"
VERBS={
 "is an ancestor of":("ancestor",1),"is a descendant of":("ancestor",-1),
 "is a subset of":("subset",1),"is a superset of":("subset",-1),
 "is strictly before":("precedence",1),"is strictly after":("precedence",-1),
 "precedes":("precedence",1),"follows":("precedence",-1),
 "is upstream of":("stream",1),"is downstream of":("stream",-1),
 "is adjacent to":("adjacent",1),"shares a border with":("adjacent",1),
 "is connected directly to":("connection",1),"is identical to":("identity",1),
 "is in the same group as":("group",1),"is in a different group from":("group_negative",1),
}
TRANS={"ancestor","subset","precedence","stream","identity","group"}
SYM={"adjacent","connection","identity","group","group_negative"}
STRICT={"ancestor","precedence","stream"}
V="|".join(map(re.escape,sorted(VERBS,key=len,reverse=True)))
def parse(s):
    m=re.fullmatch(rf"({N}) ({V}) ({N})",s)
    if not m:return None
    a,b=m[1],m[3];r,sign=VERBS[m[2]]
    return (r,a,b) if sign>0 else (r,b,a)
def closure(rows):
    es=defaultdict(set);ns=sorted({n for _,a,b in rows for n in (a,b)})
    if len(ns)>25:return None
    for r,a,b in rows:
        es[r].add((a,b))
        if r in SYM:es[r].add((b,a))
    for r in TRANS:
        e=es[r]
        for k in ns:
            for a in ns:
                if (a,k) not in e:continue
                for b in ns:
                    if (k,b) in e:e.add((a,b))
        if r in STRICT and any((n,n) in e for n in ns):return None
    # Identity substitution and explicit inequality of groups.
    same=es["identity"]|{(n,n) for n in ns}
    for r in es:
        es[r].update((x,y) for a,b in tuple(es[r]) for x in ns for y in ns if (a,x) in same and (b,y) in same)
    group=es["group"]|{(n,n) for n in ns}
    neg=es["group_negative"]
    neg.update((x,y) for a,b in tuple(neg) for x in ns for y in ns if (a,x) in group and (b,y) in group)
    if group & neg:return None
    if any((n,n) in es[r] for r in STRICT for n in ns):return None
    return es,ns
def infer(q,choices):
    q=clean(q)
    if len(q)>1500:return None
    m=re.fullmatch(r"(.+)[.;]\s*which(?: of the following)?(?: (?:statement|relationship|conclusion))? (must be true|necessarily follows|is necessarily true|must be false|cannot be true)",q)
    if not m:return None
    raw=re.sub(r"^(?:facts|relations|given|assume|suppose|premises):?\s+","",m[1])
    rows=[parse(x) for x in re.split(r"\s*[.;]\s*",raw)]
    if None in rows or not 2<=len(rows)<=30:return None
    data=closure(rows)
    if data is None:return None
    es,ns=data;hits=[]
    for i,c in enumerate(choices):
        a=parse(clean(c))
        if a is None:return None
        r,x,y=a
        if x not in ns or y not in ns:return None
        if m[2] in ("must be false","cannot be true"):
            valid=(r in STRICT and ((y,x) in es[r] or x==y)) or (r=="group" and (x,y) in es["group_negative"]) or (r=="group_negative" and (x,y) in es["group"])
        else:valid=(x,y) in es[r]
        if valid:hits.append((i,a))
    if len(hits)==1:
        i,a=hits[0];return i,"r30_binary_relation_algebra",f"typed closure of {rows}; {m[2]}",repr(a)
    return None
