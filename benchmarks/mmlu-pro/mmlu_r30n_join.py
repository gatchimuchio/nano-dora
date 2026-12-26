# SPDX-License-Identifier: Apache-2.0
"""Conjunctive role constraints and bounded, explicit relational joins."""
import re
from mmlu_model_support import clean
from mmlu_r30n_kb import kb
from mmlu_r30n_relation import WH,KIND,R,V,ROLES,VERBS,BLOCK,outcome

def conditions(s):
    parts=re.split(r",\s*(?:and\s+)?|\s+and\s+(?=(?:that |which )?(?:"+V+r")\b)",s)
    if not 2<=len(parts)<=5:return ()
    out=[]
    for p in parts:
        p=re.sub(r"^(?:that|which) ","",p)
        m=re.fullmatch(rf"({V}) (.+)",p)
        if not m:return ()
        out.append((VERBS[m[1]],m[2]))
    return tuple(out) if len(set(out))==len(out) else ()

def infer(q,choices):
    q=clean(q).strip(" :")
    if len(q)>850 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: {KIND})? ((?:{V}) .+)",q)
    if m and (cs:=conditions(m[1])):
        ns=set.intersection(*(set(g.subjects(r,o)) for r,o in cs))
        return outcome(g,choices,ns,"r30_conjunctive_role_join",f"same subject satisfies {cs}; intersection {sorted(ns)}")
    m=re.fullmatch(rf"{WH} (?:is|are|was|were) (?:the )?({R}) of (?:the )?{KIND} (?:that|which) ((?:{V}) .+)",q)
    if m:
        r=ROLES[m[1]];cs=conditions(m[2])
        if not cs:
            a=re.fullmatch(rf"({V}) (.+)",m[2]);cs=((VERBS[a[1]],a[2]),) if a else ()
        if cs:
            ns=set.intersection(*(set(g.subjects(rel,o)) for rel,o in cs))
            if len(ns)==1:
                n=next(iter(ns));return outcome(g,choices,g.values(n,r),"r30_constrained_projection",f"{cs} -> {n} --{r}--> {g.values(n,r)}")
    m=re.fullmatch(rf"{WH} (?:is|are|was|were) (?:the )?({R}) of (?:the )?({R}) of (.+)",q)
    if m:
        outer,inner=ROLES[m[1]],ROLES[m[2]];n=g.known(m[3]);vs=g.values(n,inner) if n else ()
        if len(vs)==1 and (a:=g.known(vs[0])):
            return outcome(g,choices,g.values(a,outer),"r30_nested_role_projection",f"{n} --{inner}--> {a} --{outer}--> {g.values(a,outer)}")
    return None
