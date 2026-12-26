# SPDX-License-Identifier: Apache-2.0
"""Complete finite linear-order models with explicitly typed constraints."""
from itertools import permutations
import re
from mmlu_model_support import clean,result
from mmlu_r30n_group_csp import names,LIST,NAME
ORD={"first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,"seventh":7,"eighth":8,"ninth":9}
def predicate(s,items):
    s=clean(s);m=re.fullmatch(rf"({NAME}) (?:is|comes|stands|appears|must be) (?:(immediately) )?(before|after|earlier than|later than|ahead of|behind) ({NAME})",s)
    if m and m[1] in items and m[4] in items and m[1]!=m[4]:
        a,b=(m[1],m[4]) if m[3] in ("before","earlier than","ahead of") else (m[4],m[1])
        return (lambda d:d[b]-d[a]==1) if m[2] else (lambda d:d[a]<d[b])
    m=re.fullmatch(rf"({NAME}) (?:is|must be) (not )?(?:adjacent to|next to|beside) ({NAME})",s)
    if m and m[1] in items and m[3] in items and m[1]!=m[3]:
        return lambda d:(abs(d[m[1]]-d[m[3]])==1)!=bool(m[2])
    m=re.fullmatch(rf"({NAME}) (?:is|must be) (not )?(?:in (?:the )?)?({'|'.join(ORD)}|last)(?: place| position)?",s)
    if m and m[1] in items:
        k=ORD.get(m[3],len(items))
        if k>len(items):return None
        return lambda d:(d[m[1]]==k)!=bool(m[2])
    m=re.fullmatch(rf"({NAME}) (?:is|must be) between ({NAME}) and ({NAME})",s)
    if m and len({m[1],m[2],m[3]})==3 and all(x in items for x in m.groups()):
        return lambda d:min(d[m[2]],d[m[3]])<d[m[1]]<max(d[m[2]],d[m[3]])
    m=re.fullmatch(rf"exactly (\d+) (?:items|people|positions|places) (?:are|lie|occur) between ({NAME}) and ({NAME})",s)
    if m and m[2] in items and m[3] in items and m[2]!=m[3]:
        return lambda d:abs(d[m[2]]-d[m[3]])==int(m[1])+1
    return None
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"({LIST}) (?:are|must be) (?:arranged|ordered|placed|seated) (?:in a line|in a row|in a linear order|in order)(?: from (?:left to right|first to last))?[.;:]\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    items=names(m[1])
    if not items or len(items)>8:return None
    rules=[predicate(p,items) for p in re.split(r"\s*[.;]\s*",m[2])]
    if not 1<=len(rules)<=24 or None in rules:return None
    ws=[]
    for p in permutations(items):
        d={x:i+1 for i,x in enumerate(p)}
        if all(f(d) for f in rules):ws.append(d)
    if not ws:return None
    target=m[3]
    if target in ("how many arrangements are possible","how many valid orders are there","how many different arrangements are possible"):
        return result("r32_order_model_count",f"{len(ws)} complete admissible orders",len(ws),choices)
    x=re.fullmatch(rf"which(?: (?:item|person|student))? (?:is|must be) ({'|'.join(ORD)}|last)(?: in (?:the )?order)?",target)
    if x:
        k=ORD.get(x[1],len(items));vs={n for d in ws for n,p in d.items() if p==k}
        hits=[i for i,c in enumerate(choices) if clean(c) in vs]
        if len(vs)==len(hits)==1:return hits[0],"r32_order_fixed_position",f"all {len(ws)} models agree",next(iter(vs))
    x=re.fullmatch(r"which(?: of the following)?(?: (?:statement|condition|arrangement|order))? (must be true|could be true|cannot be true|must be false|is possible)",target)
    if not x:return None
    hits=[]
    for i,c in enumerate(choices):
        f=predicate(c,items)
        if f is None:
            seq=names(clean(c))
            if not seq or set(seq)!=set(items):return None
            f=lambda d,seq=seq:all(d[n]==k+1 for k,n in enumerate(seq))
        vs=[f(d) for d in ws]
        ok=all(vs) if x[1]=="must be true" else not any(vs) if x[1] in ("cannot be true","must be false") else any(vs)
        if ok:hits.append(i)
    if len(hits)==1:return hits[0],"r32_finite_order_modal",f"{len(ws)} complete orders; {x[1]}",clean(choices[hits[0]])
    return None
