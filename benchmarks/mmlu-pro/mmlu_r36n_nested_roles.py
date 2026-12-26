# SPDX-License-Identifier: Apache-2.0
"""Multi-hop relation projection over the complete R33 graph."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
from mmlu_r32n_role_paths import resolve_phrase,BLOCK
def infer(q,choices):
    q=clean(q)
    if len(q)>900 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: (?:city|country|entity|name|person|value))? (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",q)
    if m:
        rs=resolve_phrase(g,m[2]);ns={p[-1] for p in rs}
        if len(ns)!=1 or not rs:return None
        n=next(iter(ns));r=ROLES[m[1]];vs=g.step(n,r)
        i=g.select_values(choices,vs,r)
        if i is not None:return i,"r36_scoped_role_path",repr((rs,r,vs)),term(choices[i])
    m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (.+)",q)
    if m:
        rs=resolve_phrase(g,m[2]);ns={p[-1] for p in rs}
        if len(ns)!=1 or not rs:return None
        n=next(iter(ns));r=VERBS[m[1]];vs=g.step(n,r,True)
        i=g.select(choices,vs)
        if i is not None:return i,"r36_inverse_role_path",repr((rs,r,vs)),term(choices[i])
    return None
