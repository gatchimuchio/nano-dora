# SPDX-License-Identifier: Apache-2.0
"""Contrast two named entities using both explicitly established roles."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb,term
from mmlu_r31n_claim_support import atom
from mmlu_r31n_role_queries import R,ROLES,WH,KIND,BLOCK
def infer(q,choices):
    q=clean(q);g=kb()
    if len(q)>850 or re.search(BLOCK,q):return None
    m=re.fullmatch(rf"{WH}(?: (?:statement|description|comparison|contrast))? (?:best |correctly |most accurately )?(?:distinguishes|contrasts|compares) (.+?) (?:from|with|and) (.+)",q)
    if m:
        a,b=map(g.known,m.groups())
        if not a or not b or a==b:return None
        rows=[]
        for i,c in enumerate(choices):
            parts=re.split(r"\s+(?:whereas|while|but)\s+|;\s*",clean(c))
            if len(parts)!=2:continue
            # Explicit subjects must bind to each requested entity separately.
            for x,y in ((a,b),(b,a)):
                p,z=atom(parts[0],x,g),atom(parts[1],y,g)
                if p and z and p[0] and z[0]:rows.append((i,p[1],z[1]));break
        if len(rows)==1:
            i,p,z=rows[0];return i,"r31_paired_contrast_witness",f"{p}; {z}",term(choices[i])
    m=re.fullmatch(rf"{WH}(?: (?:pair|combination|comparison))? (?:correctly identifies|identifies|gives|states) (?:the )?({R}) of (.+?) and (.+?)(?:,? respectively)?",q)
    if m:
        r=ROLES[m[1]];a,b=g.known(m[2]),g.known(m[3])
        if not a or not b or a==b:return None
        hits=[]
        for i,c in enumerate(choices):
            xs=re.split(r"\s*(?:;|,| / | and )\s*",clean(c))
            if len(xs)==2 and g.role_holds(a,r,xs[0]) and g.role_holds(b,r,xs[1]):hits.append(i)
        if len(hits)==1:return hits[0],"r31_two_subject_role_projection",f"{a}, {b} --{r}--> {choices[hits[0]]}",term(choices[hits[0]])
    return None
