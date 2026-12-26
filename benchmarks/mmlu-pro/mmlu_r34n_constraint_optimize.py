# SPDX-License-Identifier: Apache-2.0
"""Exact optimum over all feasible numeric-domain assignments."""
from mmlu_r34n_constraints import source,guarded,expression
from mmlu_structural_counterfactual import _evaluate
from mmlu_model_support import result
from fractions import Fraction as F
import re
@guarded
def infer(q,choices):
    s=source(q)
    if not s:return None
    ds,ws,t=s
    if not ws:return None
    m=re.fullmatch(r"(?:find|what is) (?:the )?(maximum|minimum) (?:value )?of (.+)",t)
    if not m:return None
    e=expression(m[2],set(ds));vs=tuple(_evaluate(e,w) for w in ws)
    if any(type(v)!=F for v in vs):return None
    v=(max if m[1]=="maximum" else min)(vs)
    return result("r34_csp_optimum",f"{m[1]} over {len(ws)} admissible assignments of {m[2]}",v,choices)
