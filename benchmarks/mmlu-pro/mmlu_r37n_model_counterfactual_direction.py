# SPDX-License-Identifier: Apache-2.0
"""Qualitative signed counterfactual on a fully identified model and output."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,one,one_field,scalar
from mmlu_r35n_logic_support import bind_text
@guarded
def infer(q,choices):
    m=re.fullmatch(r"Baseline: (.+?)\. Change only: (.+?)\. Does the output increase, decrease, or remain unchanged",raw(q),re.I)
    if not m:return None
    r=one(m[1]);old=dict(r.fields);new=old.copy();seen=set()
    for text in m[2].split(";"):
        k,v=one_field(r,text.strip())
        if k in seen or v==old[k]:return None
        seen.add(k);new[k]=v
    a,b=scalar(r),scalar(r,new)
    v="increase" if b>a else "decrease" if b<a else "remain unchanged"
    vs={"increase","increases"} if v=="increase" else {"decrease","decreases"} if v=="decrease" else {"unchanged","remain unchanged","remains unchanged"}
    return bind_text(choices,vs,"r37_model_counterfactual_direction",f"preserve all unmodified fields; exact old={a}; new={b}")
