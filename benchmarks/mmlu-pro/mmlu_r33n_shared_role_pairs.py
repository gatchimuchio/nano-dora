# SPDX-License-Identifier: Apache-2.0
"""Choose pairs with a common explicitly observed directed relation value."""
import re
from mmlu_model_support import clean
from mmlu_r33n_kb import kb,R,ROLES,WH,term
from mmlu_r31n_role_pairs import pieces
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"{WH}(?: (?:pair|combination|two))? (?:has|have|shares|share) (?:the )?same ({R})",q)
    if not m:return None
    g=kb();r=ROLES[m[1]];hits=[]
    for i,c in enumerate(choices):
        ps=pieces(c)
        if len(ps)!=2:return None
        a,b=map(g.known,ps)
        if not a or not b or a==b:return None
        av,bv=g.step(a,r),g.step(b,r)
        if not av or not bv:return None
        vs=tuple((x,y) for x in av for y in bv if g.role_equal(r,x,y))
        if vs:hits.append((i,a,b,vs))
    if len(hits)==1:
        i,a,b,vs=hits[0];return i,"r33_shared_role_pair",f"{a}, {b} share {r} {vs}",term(choices[i])
    return None
