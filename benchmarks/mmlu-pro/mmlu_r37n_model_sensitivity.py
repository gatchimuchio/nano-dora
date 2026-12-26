# SPDX-License-Identifier: Apache-2.0
"""Exact finite-difference sensitivity for two explicit unitless input values."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_composition import evaluate
from mmlu_model_support import number,result
@guarded
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Model sensitivity: (.+?)\. Change @x from (.+?) to (.+?)\. Find the output change per unit of @x",q,re.I)
    if not m or m[1].count("@x")!=1:return None
    a,b=number(m[2]),number(m[3])
    if a==b:return None
    o,(v,w)=evaluate([m[1].replace("@x",str(x)) for x in (a,b)])
    if o.units:return None
    return result("r37_model_sensitivity",f"exact secant slope for one output law; ({a},{v}) to ({b},{w})",(w-v)/(b-a),choices)
