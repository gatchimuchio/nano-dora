# SPDX-License-Identifier: Apache-2.0
"""Multiple subject-role-object claims as a conjunction preserving source subjects."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_kb import kb,R,ROLES
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(rf"which pair of entities respectively has (?:the )?({R}) (?:of|equal to) (.+?) and (?:the )?({R}) (?:of|equal to) (.+)",clean(q))
    if not m:return None
    g=kb();r,s=ROLES[m[1]],ROLES[m[3]];a,b=g.resolve(m[2]),g.resolve(m[4])
    if not a or not b:return None
    hits=[]
    for i,c in enumerate(choices):
        ps=tuple(x.strip() for x in clean(c).strip("()").split(";"))
        if len(ps)!=2:continue
        n,k=map(g.known,ps)
        if not n or not k or n==k:continue
        if any(g.role_equal(r,v,a) for v in g.step(n,r)) and any(g.role_equal(s,v,b) for v in g.step(k,s)):hits.append((i,n,k))
    if len(hits)==1:
        i,n,k=hits[0];return i,"r36_entity_role_pairs",f"explicit ordered subject-role assertions {n}.{r}={a}; {k}.{s}={b}",clean(choices[i])
