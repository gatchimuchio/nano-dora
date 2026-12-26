# SPDX-License-Identifier: Apache-2.0
"""Join two potentially different typed roles via their explicitly shared value."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,R,ROLES,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"which entity has (?:the )?({R}) equal to (?:the )?({R}) of (.+)",q)
    if not m:return None
    g=kb();r,s=map(ROLES.get,m.groups()[:2]);n=g.known(m[3])
    if not n:return None
    vs=g.step(n,s)
    if not vs:return None
    hits=[]
    for i,c in enumerate(choices):
        a=g.known(c)
        if not a:return None
        vals=g.step(a,r)
        if any(g.role_equal(r,x,y) for x in vals for y in vs):hits.append(i)
    if len(hits)==1:return hits[0],"r37_role_shared_join",f"explicit join {r} = {n}.{s} in {vs}",term(choices[hits[0]])
