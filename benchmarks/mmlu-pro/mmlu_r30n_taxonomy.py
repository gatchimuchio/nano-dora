# SPDX-License-Identifier: Apache-2.0
"""Hierarchical class queries and shared-category paths."""
import re
from mmlu_model_support import clean
from mmlu_r30n_kb import kb,term
from mmlu_r30n_relation import WH,KIND,BLOCK

def infer(q,choices):
    q=clean(q).strip(" :");g=kb()
    if len(q)>600 or re.search(BLOCK,q):return None
    for p in (rf"{WH}(?: {KIND})? (?:is|are) (?:the )?(?:class|category|superclass|more general category|broader category|type) (?:of|for) (.+)",
              rf"(?:to )?{WH}(?: (?:class|category|family|group))? (?:does|do) (.+?) belong",
              rf"(.+?) (?:belongs|belong) to {WH}(?: (?:class|category|group))?"):
        m=re.fullmatch(p,q)
        if m:
            n=g.known(m[1]);rows=[(i,p) for i,c in enumerate(choices) if (p:=g.path(n,c))] if n else []
            if len(rows)==1:
                i,p=rows[0];return i,"r30_taxonomy_parent"," -> ".join(p),p[-1]
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:is|are) (?:a |an |the )?(?:member|subtype|example|type|instance) of both (.+?) and (.+)",q)
    if m:
        rows=[(i,p1,p2) for i,c in enumerate(choices) if (p1:=g.path(c,m[1])) and (p2:=g.path(c,m[2]))]
        if len(rows)==1:
            i,a,b=rows[0];return i,"r30_taxonomy_intersection",repr((a,b)),term(choices[i])
    m=re.fullmatch(rf"{WH}(?: (?:class|category|group|type))? (?:includes|contains|encompasses) both (.+?) and (.+)",q)
    if m:
        rows=[(i,a,b) for i,c in enumerate(choices) if (a:=g.path(m[1],c)) and (b:=g.path(m[2],c))]
        if len(rows)==1:
            i,a,b=rows[0];return i,"r30_common_category",repr((a,b)),term(choices[i])
    return None
