# SPDX-License-Identifier: Apache-2.0
"""Bind two different typed values to one fixed subject, without swapping roles."""
import re
from mmlu_model_support import clean
from mmlu_r32n_kb import kb,R,ROLES,WH,term
from mmlu_r32n_role_paths import BLOCK
from mmlu_r31n_role_pairs import pieces
def infer(q,choices):
    q=clean(q)
    if re.search(BLOCK,q):return None
    m=re.fullmatch(rf"{WH}(?: (?:pair|combination|option))? (?:correctly |accurately )?(?:states|gives|identifies|lists) (?:the )?({R}) and ({R}) of (.+?)(?:,? respectively)?",q)
    if not m:return None
    g=kb();n=g.known(m[3]);r,s=ROLES[m[1]],ROLES[m[2]]
    if n is None or r==s:return None
    a,b=g.step(n,r),g.step(n,s)
    if not a or not b:return None
    hits=[]
    for i,c in enumerate(choices):
        ps=pieces(c)
        if len(ps)!=2:continue
        if any(g.role_equal(r,ps[0],v) for v in a) and any(g.role_equal(s,ps[1],v) for v in b):hits.append(i)
    if len(hits)==1:return hits[0],"r32_two_role_projection",repr((n,r,a,s,b)),term(choices[hits[0]])
    return None
