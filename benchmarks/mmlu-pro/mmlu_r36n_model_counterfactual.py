# SPDX-License-Identifier: Apache-2.0
"""Update only explicitly identified model observations, preserving all other fields."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_model_prose_support import raw,one,one_field,scalar
from mmlu_model_support import result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"Baseline: (.+?)\. Change only: (.+?)\. (Find the new output|Find the change in output|Find the ratio of new output to baseline)",raw(q),re.I)
    if not m:return None
    r=one(m[1]);old=dict(r.fields);new=old.copy();seen=set()
    for item in m[2].split(";"):
        k,v=one_field(r,item.strip())
        if k in seen or v==old[k]:return None
        seen.add(k);new[k]=v
    if not seen:return None
    a,b=scalar(r),scalar(r,new);tr=f"same model and output law; preserve {sorted(set(old)-seen)}; change {sorted(seen)}; baseline {a}, revised {b}"
    t=m[3].lower();o=r.output
    if t.startswith("find the ratio"):return result("r36_model_counterfactual_ratio",tr,b/a,choices)
    v=b if t=="find the new output" else b-a
    return result("r36_model_counterfactual",tr,v,choices,o.kind,units=o.units)
