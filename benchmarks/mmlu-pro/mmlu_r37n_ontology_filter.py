# SPDX-License-Identifier: Apache-2.0
"""Combine independently verified class and role restrictions on a named entity."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
from mmlu_r32n_role_paths import BLOCK
def infer(q,choices):
    q=clean(q)
    if len(q)>1000 or re.search(BLOCK,q):return None
    # The class is explicitly part of each alternative's required witness.
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:is|are) (?:an? |the )?(?:example|member|instance|type|kind) of (.+?) (?:that|which) ({V}) (.+)",q)
    if not m:return None
    g=kb();parent=g.resolve(m[1]);r=VERBS[m[2]];v=m[3];rows=[]
    if not parent:return None
    subjects=set(g.step(v,r,True))
    for i,c in enumerate(choices):
        n=g.known(c)
        if n and n in subjects and (path:=g.path(n,parent)):rows.append((i,n,path))
    if len(rows)==1:
        i,n,path=rows[0];return i,"r37_taxonomy_role_restriction",f"{path}; {n} --{r}--> {v}",n
    return None
