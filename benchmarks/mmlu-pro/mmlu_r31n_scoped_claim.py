# SPDX-License-Identifier: Apache-2.0
"""Scoped truth, exception and all/none queries with explicit witnesses."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb
from mmlu_r31n_claim_support import evaluate
from mmlu_r31n_role_queries import WH
def infer(q,choices):
    q=clean(q);g=kb();topic=None;exception=False
    m=re.fullmatch(rf"{WH}(?: (?:statement|description|claim|assertion))? (?:is|are) (?:the )?(?:most |factually )?(accurate|true|correct|false|incorrect|not accurate|not correct|not true)(?: (?:about|regarding|concerning|with respect to) (.+))?",q)
    if not m:
        m=re.fullmatch(r"(?:regarding|concerning|with respect to|in relation to) (.+?),?\s+which(?: of the following)?(?: statement| claim| description)? (?:is|are) (true|false|correct|incorrect|accurate)",q)
        if m:topic=g.known(m[1]);want=m[2] in ("true","correct","accurate")
        else:
            m=re.fullmatch(r"all of the following (?:statements|claims|assertions) (?:about|regarding|concerning) (.+?) are (?:true|correct|accurate) except(?: for)?",q)
            if not m:return None
            topic=g.known(m[1]);want=False;exception=True
        if not topic:return None
    else:
        want=m[1] in ("accurate","true","correct")
        if m[2]:
            topic=g.known(m[2])
            if not topic:return None
    rows=[];meta=[]
    for i,c in enumerate(choices):
        z=clean(c)
        if z in ("all of the above","all of these","none of the above","none of these"):
            meta.append((i,z.startswith("all")))
        else:rows.append((i,evaluate(c,topic,g)))
    if exception and any(v is None for _,v in rows):return None
    hits=[(i,r[1]) for i,r in rows if r and r[0]==want]
    if meta:
        if any(r is None for _,r in rows) or len(meta)!=1:return None
        i,all_flag=meta[0]
        # Meta-option is supported only when every individual property has
        # the relevant truth status, not when underlying observations are unknown.
        if all_flag and len(hits)==len(rows):return i,"r31_scoped_claim_all",repr(rows),str(want).lower()
        if not all_flag and not hits:return i,"r31_scoped_claim_none",repr(rows),str(want).lower()
    if len(hits)==1:
        i,t=hits[0];return i,"r31_scoped_claim_truth",t,str(want).lower()
    return None
