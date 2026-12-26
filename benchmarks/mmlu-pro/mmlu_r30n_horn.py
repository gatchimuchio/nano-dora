# SPDX-License-Identifier: Apache-2.0
"""Named, signed properties and universally quantified conjunctive rules.

The finite closure represents only stated facts and implications, never a
closed-world assumption. An explicit contradictory closure suspends.
"""
import re
from mmlu_model_support import clean

NAME=r"[a-z][a-z0-9-]{0,23}"
PROPERTY=r"[a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*){0,4}"
def prop(raw):
    s=re.sub(r"^(?:a|an|the) ","",raw.strip())
    neg=s.startswith("not ")
    if neg:s=s[4:];s=re.sub(r"^(?:a|an|the) ","",s)
    if not re.fullmatch(PROPERTY,s) or re.search(r"\b(?:and|or|if|unless|not|never|every|some|all|no|either|only)\b",s):return None
    return s,not neg

def props(s):
    values=tuple(prop(p) for p in re.split(r"\s+and\s+(?:(?:is|are) )?",s))
    if not 1<=len(values)<=5 or None in values or len(set(values))!=len(values):return ()
    return values

def fact(s):
    m=re.fullmatch(rf"({NAME}) (?:is|has the property of) (.+)",s)
    if not m or m[1] in ("it","all","every","each","some","no","anyone","everyone","someone","nobody"):return None
    p=props(m[2]);return (m[1],p) if p else None

def rule(s):
    forms=(
      r"if (?:an? (?:object|person|item|entity|individual)|someone|something|anyone) is (.+?),? (?:then )?(?:it|they|that (?:object|person|item|entity|individual)) (?:is|are) (.+)",
      r"(?:any|each|every) (?:object|person|item|entity|individual) (?:that|who) is (.+?) is (.+)",
      r"(?:all|any) (?:objects|people|items|entities|individuals) (?:that|who) are (.+?) are (.+)",
    )
    for f in forms:
        m=re.fullmatch(f,s)
        if m:
            a,b=props(m[1]),props(m[2])
            if a and b:return a,b
    return None

def infer(q,choices):
    q=clean(q)
    if len(q)>1700:return None
    m=re.fullmatch(r"(.+)[.;]\s*which(?: one)?(?: of the following)?(?: statement| conclusion| assertion)? (must be true|necessarily follows|follows logically|is necessarily true|must be false|cannot be true)",q)
    if not m:return None
    raw=re.sub(r"^(?:facts|rules|premises|assumptions|given(?: the following)?|suppose|assume)(?::| that)?\s+","",m[1])
    rs=[];fs={}
    for part in re.split(r"\s*[.;]\s*",raw):
        if (r:=rule(part)):rs.append(r)
        elif (f:=fact(part)):fs.setdefault(f[0],set()).update(f[1])
        else:return None
    if not rs or not fs or len(rs)>24 or len(fs)>20:return None
    for n,known in fs.items():
        for _ in range(128):
            before=len(known)
            for a,b in rs:
                if set(a)<=known:known.update(b)
            if any((p,not sign) in known for p,sign in known):return None
            if len(known)==before:break
        else:return None
    hits=[];mode=m[2]
    for i,c in enumerate(choices):
        f=fact(clean(c))
        if not f:return None
        n,ps=f;known=fs.get(n,set())
        valid=any((p,not sign) in known for p,sign in ps) if mode in ("must be false","cannot be true") else set(ps)<=known
        if valid:hits.append((i,n,ps))
    if len(hits)!=1:return None
    i,n,ps=hits[0]
    return i,"r30_signed_horn_closure",f"explicit rules {rs}; closure for {n}: {sorted(fs.get(n,()))}",repr(ps)
