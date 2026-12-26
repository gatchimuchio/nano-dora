# SPDX-License-Identifier: Apache-2.0
"""Determine conditional separation through collider and ancestor structure."""
import re
from mmlu_r34n_dag import read,names,dsep
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(r"which conditioning set d-separates (\{[^{}]+\}) from (\{[^{}]+\})",t)
    if m:
        x,y=map(names,m.groups());hits=[i for i,c in enumerate(choices) if dsep(ns,es,x,y,names(clean(c)))]
        if len(hits)==1:return hits[0],"r34_d_separation_set",f"ancestral moral graph for {x} and {y}",clean(choices[hits[0]])
    m=re.fullmatch(r"are (\{[^{}]+\}) and (\{[^{}]+\}) d-separated given (\{[^{}]*\})",t)
    if m:
        x,y,z=map(names,m.groups());v=dsep(ns,es,x,y,z);label="yes" if v else "no"
        hits=[i for i,c in enumerate(choices) if clean(c)==label]
        if len(hits)==1:return hits[0],"r34_d_separation_truth",f"ancestral moral graph conditioned on {z}",label
    return None
