# SPDX-License-Identifier: Apache-2.0
"""Weighted expected output over complete scenarios of one exact law."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_model_composition import evaluate
from mmlu_model_support import number,result
@guarded
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Weighted scenarios: (.+)\. Find the weighted mean output",q,re.I)
    if not m:return None
    raws=[];weights=[]
    for s in m[1].split(" || "):
        a=re.fullmatch(r"weight=(.+?): (.+)",s,re.I)
        if not a:return None
        w=number(a[1])
        if not 0<w<=1:return None
        weights.append(w);raws.append(a[2])
    if len(raws)<2 or sum(weights)!=1:return None
    out,vs=evaluate(raws);v=sum(w*x for w,x in zip(weights,vs))
    return result("r35_model_weighted",f"same exact output law; explicitly normalized scenario weights {weights}; outputs {vs}",v,choices,out.kind,units=out.units)
