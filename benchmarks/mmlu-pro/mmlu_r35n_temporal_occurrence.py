# SPDX-License-Identifier: Apache-2.0
"""Temporal formula support, earliest/latest occurrence and count."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import formula
from mmlu_r35n_temporal_trace import read,evaluator,OPS
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    n,vs,t=r
    m=re.fullmatch(r"(how many positions satisfy|find the earliest position satisfying|find the latest position satisfying) (.+)",t)
    if not m:return None
    f=formula(m[2],vs,OPS);run=evaluator(n,vs);ks=tuple(k for k in range(n) if run(f,k))
    if m[1].startswith("how many"):v=len(ks)
    elif ks:v=min(ks) if "earliest" in m[1] else max(ks)
    else:return None
    return result("r35_temporal_support",f"positions satisfying formula {ks}",v,choices)
