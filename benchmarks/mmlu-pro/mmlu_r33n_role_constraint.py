# SPDX-License-Identifier: Apache-2.0
"""Conjoin named role constraints with fixed subject identity across graph waves."""
import re
from mmlu_model_support import clean
from mmlu_r33n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
from mmlu_r32n_role_paths import resolve_phrase
def infer(q,choices):
    q=clean(q);g=kb()
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:has|had) (?:a |an |the )?({R}) (?:of|as) (.+?) and (?:has|had) (?:a |an |the )?({R}) (?:of|as) (.+)",q)
    if not m:return None
    r,s=ROLES[m[1]],ROLES[m[3]]
    ps,qs=resolve_phrase(g,m[2]),resolve_phrase(g,m[4])
    a,b={x[-1] for x in ps},{x[-1] for x in qs}
    if len(a)!=1 or len(b)!=1:return None
    v,w=next(iter(a)),next(iter(b))
    both=set(g.step(v,r,True))&set(g.step(w,s,True))
    i=g.select(choices,both)
    if i is not None:return i,"r33_resolved_role_conjunction",f"{r}={v}; {s}={w}; subjects {sorted(both)}",term(choices[i])
    return None
