# SPDX-License-Identifier: Apache-2.0
"""Detect logically redundant premises by removing each in turn."""
from mmlu_r34n_constraints import read,models,guarded
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ds,ts,t=r
    if t not in ("which numbered constraint is redundant","how many constraints are redundant when individually removed"):return None
    if len(ts)>12 or not models(ds,ts):return None
    redundant=[]
    for i,f in enumerate(ts):
        ws=models(ds,ts[:i]+ts[i+1:])
        if ws and all(tuple(f(w) for w in ws)):redundant.append(i+1)
    if t.startswith("how many"):return result("r34_csp_redundancy_count",f"individually removable premises {redundant}",len(redundant),choices)
    if len(redundant)!=1:return None
    hits=[i for i,c in enumerate(choices) if clean(c) in (str(redundant[0]),f"constraint {redundant[0]}")]
    if len(hits)==1:return hits[0],"r34_csp_redundant_premise",f"unique redundant premise {redundant[0]}",str(redundant[0])
    return None
