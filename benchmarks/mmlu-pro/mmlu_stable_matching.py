# SPDX-License-Identifier: Apache-2.0
"""One-to-one stable matching with complete strict rankings and declared proposers."""
from collections import deque
import re
from mmlu_model_support import clean,result
NAME=r"[a-z][a-z0-9_-]{0,23}"
def _preferences(raw):
    out={}
    for row in re.split(r"[;,]\s*",raw):
        m=re.fullmatch(rf"({NAME})\s*[:=]\s*({NAME}(?:\s*>\s*{NAME})+)",row)
        if not m or m[1] in out:raise ValueError("invalid preference row")
        ranking=tuple(re.split(r"\s*>\s*",m[2]))
        if len(set(ranking))!=len(ranking):raise ValueError("duplicate preference")
        out[m[1]]=ranking
    if not 2<=len(out)<=50:raise ValueError("matching size")
    return out
def _validate(a,b):
    if len(a)!=len(b) or set(a)&set(b) or any(set(p)!=set(b) for p in a.values()) or any(set(p)!=set(a) for p in b.values()):raise ValueError("incomplete or overlapping participants")
def defer(a,b):
    _validate(a,b)
    waiting=deque(a);offers={x:0 for x in a};held={};rank={x:{v:i for i,v in enumerate(p)} for x,p in b.items()}
    while waiting:
        x=waiting.popleft();y=a[x][offers[x]];offers[x]+=1
        if y not in held:held[y]=x
        elif rank[y][x]<rank[y][held[y]]:waiting.append(held[y]);held[y]=x
        else:waiting.append(x)
    return {v:k for k,v in held.items()},sum(offers.values())
def blocks(a,b,matching):
    _validate(a,b)
    if set(matching)!=set(a) or set(matching.values())!=set(b):raise ValueError("partial matching")
    inv={y:x for x,y in matching.items()}
    return {(x,y) for x in a for y in b if a[x].index(y)<a[x].index(matching[x]) and b[y].index(x)<b[y].index(inv[y])}
def _assignment(raw):
    m={}
    for item in re.split(r"\s*[,;]\s*",raw):
        r=re.fullmatch(rf"({NAME})\s*(?:=|-)\s*({NAME})",item)
        if not r or r[1] in m:raise ValueError("matching assignment")
        m[r[1]]=r[2]
    return m
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:one-to-one matching|stable matching problem|matching preferences)\s*:\s*(?:group a|side a)\s*:\s*(.+?)[.;]\s*(?:group b|side b)\s*:\s*(.+?)[.;]\s*((?:using|if|which|is|count|how many|given|what).+)",q)
    if not m:return None
    try:
        a,b=_preferences(m[1]),_preferences(m[2]);_validate(a,b)
        t=m[3];trace="with strict complete preferences, compute deferred acceptance by repeated proposals and rank-preserving tentative assignments"
        p=re.fullmatch(rf"(?:using deferred acceptance with group ([ab]) proposing|if group ([ab]) proposes using deferred acceptance),? (?:who is matched with|who is the partner of) ({NAME})",t)
        if p:
            left=(p[1] or p[2])=="a";d,n=defer(a,b) if left else defer(b,a)
            both={**d,**{v:k for k,v in d.items()}}
            if p[3] not in both:return None
            label=both[p[3]];hits=[i for i,c in enumerate(choices) if clean(c)==label]
            return (hits[0],"deferred_acceptance_partner",trace,label) if len(hits)==1 else None
        p=re.fullmatch(r"using deferred acceptance with group ([ab]) proposing,? how many proposals are made",t)
        if p:
            d,n=defer(a,b) if p[1]=="a" else defer(b,a)
            return result("deferred_acceptance_proposals",trace,n,choices,units=("proposals",))
        if t=="which matching is stable":
            valid=[]
            for i,c in enumerate(choices):
                d=_assignment(clean(c))
                if not blocks(a,b,d):valid.append(i)
            return (valid[0],"stable_matching_blocking_pair","verify each complete matching against all potential mutually preferred pairs",repr(_assignment(clean(choices[valid[0]])))) if len(valid)==1 else None
        p=re.fullmatch(r"given matching\s*:\s*(.+)[.;]\s*(is this matching stable|how many blocking pairs exist)",t)
        if p:
            x=blocks(a,b,_assignment(p[1]));trace="count pairs whose members both strictly prefer each other over assigned partners"
            if p[2].startswith("how"):return result("stable_matching_block_count",trace,len(x),choices,units=("pairs",))
            label="no" if x else "yes";hits=[i for i,c in enumerate(choices) if clean(c)==label]
            return (hits[0],"stable_matching_check",trace,label) if len(hits)==1 else None
    except (ValueError,KeyError,IndexError):return None
