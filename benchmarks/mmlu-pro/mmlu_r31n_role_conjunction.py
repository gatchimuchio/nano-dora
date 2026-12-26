# SPDX-License-Identifier: Apache-2.0
"""Bind multiple nominal or verbal constraints to one graph subject."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb,term
from mmlu_r31n_role_queries import R,V,ROLES,VERBS,WH,KIND,BLOCK,out
def clause(raw):
    s=re.sub(r"^(?:that|which|it) ","",raw.strip())
    m=re.fullmatch(rf"(?:has|have|had) (?:a |an |the )?({R}) (?:of|as|:) (.+)",s)
    if m:return ROLES[m[1]],m[2]
    m=re.fullmatch(rf"(?:its|the) ({R}) (?:is|are|was|were) (.+)",s)
    if m:return ROLES[m[1]],m[2]
    m=re.fullmatch(rf"({V}) (.+)",s)
    if m:return VERBS[m[1]],m[2]
    return None
def parse(s):
    # Separate only where the next conjunct explicitly starts another role.
    parts=re.split(r"(?:,\s*(?:and\s+)?|\s+and\s+)(?=(?:(?:that|which|it) )?(?:has |have |had |its |the |"+V+r")\b)",s)
    if not 1<=len(parts)<=6:return ()
    rs=tuple(clause(p) for p in parts)
    return rs if None not in rs and len(set(rs))==len(rs) else ()
def infer(q,choices):
    q=clean(q)
    if len(q)>900 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:both )?(.+)",q)
    if m:
        cs=parse(m[1])
        if len(cs)>=2:
            ns=set.intersection(*(set(g.role_subjects(r,v)) for r,v in cs))
            i=g.select(choices,ns)
            if i is not None:return i,"r31_role_nominal_conjunction",f"{cs} share subject: {sorted(ns)}",term(choices[i])
    m=re.fullmatch(rf"(?:what|which) (?:is|was|are|were) (?:the )?({R}) of (?:the )?{KIND} (?:that|which) (.+)",q)
    if m:
        r=ROLES[m[1]];cs=parse(m[2])
        if cs:
            ns=set.intersection(*(set(g.role_subjects(k,v)) for k,v in cs))
            if len(ns)==1:
                n=next(iter(ns));vs=g.values(n,r)
                return out(g,choices,vs,r,"r31_constrained_role_projection",f"{cs} -> {n} --{r}--> {vs}")
    return None
