# SPDX-License-Identifier: Apache-2.0
"""Compare two roles without treating missing facts as negative facts."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,R,ROLES,term
from mmlu_r31n_role_pairs import pieces
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"which(?: of the following)? pair (?:has|shares) (?:the )?same ({R}) but (?:a )?different ({R})",q)
    if not m or m[1]==m[2]:return None
    g=kb();r,s=map(ROLES.get,m.groups());hits=[]
    # Restrict unequal values to explicit point roles, not open-ended roles.
    if s not in ("year","start_year","end_year","capital","seat"):return None
    for i,c in enumerate(choices):
        ps=pieces(c)
        if len(ps)!=2:return None
        a,b=map(g.known,ps)
        if not a or not b or a==b:return None
        av,bv=g.step(a,r),g.step(b,r);ax,bx=g.step(a,s),g.step(b,s)
        if len(av)!=1 or len(bv)!=1 or len(ax)!=1 or len(bx)!=1:return None
        if g.role_equal(r,av[0],bv[0]) and not g.role_equal(s,ax[0],bx[0]):hits.append(i)
    if len(hits)==1:return hits[0],"r36_role_same_different",f"singleton explicit {r} and {s} for each pair",term(choices[hits[0]])
    return None
