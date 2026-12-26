# SPDX-License-Identifier: Apache-2.0
"""Three ordered role values bound to one explicit subject."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,R,ROLES,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"which(?: of the following)? (?:triple|combination) (?:correctly )?(?:lists|identifies|gives) (?:the )?({R}),\s*({R}),? and ({R}) of (.+?)(?:,? respectively)?",q)
    if not m:return None
    g=kb();rs=tuple(ROLES[r] for r in m.groups()[:3]);n=g.known(m[4])
    if not n or len(set(rs))!=3:return None
    vs=[g.step(n,r) for r in rs]
    if not all(vs):return None
    hits=[]
    for i,c in enumerate(choices):
        ps=tuple(x.strip() for x in clean(c).strip("()").split(";"))
        if len(ps)!=3:continue
        if all(any(g.role_equal(r,x,o) for o in v) for r,x,v in zip(rs,ps,vs)):hits.append(i)
    if len(hits)==1:return hits[0],"r37_triple_role_values",f"{n}; roles {rs}; explicit values {vs}",term(choices[hits[0]])
    return None
