# SPDX-License-Identifier: Apache-2.0
"""Determine the one missing field of a complete typed model over a stated finite range."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,one,scalar
from mmlu_model_support import result,number
@guarded
def infer(q,choices):
    m=re.fullmatch(r"Model with one missing observation: (.+?)\. Allowed numeric values=\{([^{}]+)\}\. Required output=(.+?)\. Which value fills the missing observation",raw(q),re.I)
    if not m or m[1].count("@missing")!=1:return None
    vs=tuple(number(x.strip()) for x in m[2].split(","))
    if not 2<=len(vs)<=40 or len(vs)!=len(set(vs)):return None
    target=number(m[3]);rows=[];base=None;varying=None
    for v in vs:
        r=one(m[1].replace("@missing",str(v)))
        if r.output.units or r.output.kind not in ("rate","number") or r.output.approximate:return None
        if base is None:base=r
        if r.model is not base.model or r.output is not base.output:return None
        change={k for (k,a),(_,b) in zip(base.fields,r.fields) if a!=b}
        if change:
            if len(change)!=1 or (varying is not None and varying!=change):return None
            varying=change
        if scalar(r)==target:rows.append(v)
    if len(rows)!=1 or varying is None:return None
    return result("r37_model_missing_field",f"complete model and fixed fields; tested stated values {vs}; only one matches required output",rows[0],choices)
