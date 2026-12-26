# SPDX-License-Identifier: Apache-2.0
"""Finite assignment CSP with explicit group domains and cardinalities."""
from itertools import product
import re
from mmlu_model_support import clean,result
NAME=r"[a-z][a-z0-9-]{0,23}"
LIST=rf"{NAME}(?:\s*,\s*{NAME})+(?:,?\s+and\s+{NAME})?|{NAME}\s+and\s+{NAME}"
def names(s):
    a=tuple(x.strip() for x in re.split(r",\s*(?:and\s+)?|\s+and\s+",s))
    return a if 2<=len(a)<=9 and len(set(a))==len(a) and all(re.fullmatch(NAME,x) for x in a) else ()
def constraint(s,people,groups):
    m=re.fullmatch(rf"({NAME}) (?:is|must be|is assigned|belongs) (not )?(?:in|to) (?:group |team )?({NAME})",s)
    if m and m[1] in people and m[3] in groups:
        return lambda d:(d[m[1]]==m[3])!=bool(m[2])
    m=re.fullmatch(rf"({NAME}) and ({NAME}) (?:are|must be|are assigned) (?:in|to) (?:the )?(same|different) (?:groups?|teams?)",s)
    if m and m[1] in people and m[2] in people and m[1]!=m[2]:
        return lambda d:(d[m[1]]==d[m[2]])==(m[3]=="same")
    m=re.fullmatch(rf"(?:exactly |at least |at most )?(\d+) (?:people|persons?|students?|members?|items?) (?:are|must be|are assigned) (?:in|to) (?:team |group )?({NAME})",s)
    if m and m[2] in groups and 0<=int(m[1])<=len(people):
        op= (lambda a,b:a>=b) if s.startswith("at least ") else (lambda a,b:a<=b) if s.startswith("at most ") else (lambda a,b:a==b)
        return lambda d:op(sum(v==m[2] for v in d.values()),int(m[1]))
    return None
def infer(q,choices):
    q=clean(q)
    if len(q)>1600:return None
    m=re.fullmatch(rf"({LIST}) (?:are each assigned to exactly one of|each belong to exactly one of|must each belong to one of) (?:the )?(?:teams?|groups?) ({LIST})[.;:]\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    ps,gs=names(m[1]),names(m[2])
    if not ps or not gs or set(ps)&set(gs) or len(gs)**len(ps)>120000:return None
    rules=[constraint(s,ps,gs) for s in re.split(r"\s*[.;]\s*",m[3])]
    if not rules or None in rules:return None
    worlds=[]
    for values in product(gs,repeat=len(ps)):
        d=dict(zip(ps,values))
        if all(f(d) for f in rules):worlds.append(d)
    if not worlds:return None
    target=m[4]
    if target in ("how many assignments are possible","how many valid assignments are there"):
        return result("r30_grouping_count",f"{len(worlds)} admissible complete assignments",len(worlds),choices)
    m=re.fullmatch(rf"(?:which|what) (?:team|group) (?:is|must) ({NAME}) (?:be )?(?:assigned to|in|belong to)",target)
    if m and m[1] in ps:
        vals={d[m[1]] for d in worlds};hits=[i for i,c in enumerate(choices) if clean(c) in vals]
        if len(vals)==len(hits)==1:return hits[0],"r30_grouping_fixed",f"all {len(worlds)} complete assignments agree",next(iter(vals))
    m=re.fullmatch(r"which(?: of the following)?(?: statement| assignment| condition)? (must be true|could be true|cannot be true|must be false|is possible)",target)
    if not m:return None
    hits=[]
    for i,c in enumerate(choices):
        f=constraint(clean(c),ps,gs)
        if f is None:return None
        values=[f(d) for d in worlds]
        valid=all(values) if m[1]=="must be true" else not any(values) if m[1] in ("cannot be true","must be false") else any(values)
        if valid:hits.append(i)
    if len(hits)==1:return hits[0],"r30_grouping_modal",f"{len(worlds)} complete assignments; {m[1]}",clean(choices[hits[0]])
    return None
