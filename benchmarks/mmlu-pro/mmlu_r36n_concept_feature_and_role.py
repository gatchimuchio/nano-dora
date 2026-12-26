# SPDX-License-Identifier: Apache-2.0
"""Conjoin independent concept feature evidence with an explicit typed relation."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_kb import kb,R,ROLES
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(rf"which concept is described by (.+?) and has (?:the )?({R}) (?:of|equal to) (.+)",clean(q))
    if not m:return None
    g=kb();r=ROLES[m[2]];obj=g.resolve(m[3])
    if not obj:return None
    hits=[]
    for i,c in enumerate(choices):
        n=g.known(c)
        if not n:continue
        w=g.describe(m[1],n)
        if w and any(g.role_equal(r,v,obj) for v in g.step(n,r)):hits.append((i,n,w))
    if len(hits)==1:
        i,n,w=hits[0];return i,"r36_concept_feature_role",f"independent feature witness {w}; explicit {n}.{r}={obj}",n
