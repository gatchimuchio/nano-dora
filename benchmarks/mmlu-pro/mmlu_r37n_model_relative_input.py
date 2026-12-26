# SPDX-License-Identifier: Apache-2.0
"""Relative change of exactly one named scalar observation, not percentage points."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,one,scalar
from mmlu_model_support import result,number
@guarded
def infer(q,choices):
    m=re.fullmatch(r"Baseline: (.+?)\. (Increase|Decrease) only (?:the )?(.+?) by (\d+(?:\.\d+)?)% relative to baseline\. (Find the new output|Find the relative change in output)",raw(q),re.I)
    if not m:return None
    r=one(m[1]);hits=[k for k,f in r.model.fields.items() if f.kind not in ("vector","matrix") and re.fullmatch(f.names,m[3],re.I)]
    if len(hits)!=1:return None
    k=hits[0];old=dict(r.fields);v=old[k];change=number(m[4])/100
    if v<=0 or not 0<change<=10 or (m[2].lower()=="decrease" and change>1):return None
    new=old.copy();new[k]=v*(1+change if m[2].lower()=="increase" else 1-change)
    a,b=scalar(r),scalar(r,new)
    if m[5].lower().startswith("find the relative"):
        if not a:return None
        return result("r37_model_relative_input_change",f"changed {k} from {v} to {new[k]}, original output {a}, revised {b}",(b-a)/a,choices,"rate")
    return result("r37_model_relative_input_output",f"changed {k} from {v} to {new[k]}; preserve all other observations",b,choices,r.output.kind,units=r.output.units)
