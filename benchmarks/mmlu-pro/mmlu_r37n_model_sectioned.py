# SPDX-License-Identifier: Apache-2.0
"""Reorder labeled natural-language record sections without dropping observations."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,route
@guarded
def infer(q,choices):
    s=raw(q)
    markers=list(re.finditer(r"(?:^|\. )(context|observations|goal|given data|requested quantity):\s*",s,re.I))
    if len(markers)!=3 or markers[0].start()!=0:return None
    aliases={"given data":"observations","requested quantity":"goal"};d={}
    for i,m in enumerate(markers):
        k=m[1].lower();k=aliases.get(k,k)
        if k in d:return None
        v=s[m.end():markers[i+1].start() if i<2 else len(s)].strip()
        if not v:return None
        d[k]=v
    if set(d)!={"context","observations","goal"}:return None
    return route(d["context"]+": "+d["observations"]+". Find "+d["goal"],choices,"r37_model_sectioned")
