# SPDX-License-Identifier: Apache-2.0
"""Abduction-action-prediction using the same exogenous state in each world."""
import re
from fractions import Fraction as F
from mmlu_r33n_causal_population import read,distributions
from mmlu_structural_counterfactual import solve
from mmlu_r34n_causal_conditional import binary_literals,match
from mmlu_model_support import result
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    eq,ps,t=r
    m=re.fullmatch(r"(?:find|calculate|what is) (?:the )?counterfactual probability of (.+?) under do\((.+)\) given factual (.+)",t)
    if not m:return None
    event,do,obs=map(binary_literals,m.groups());num=den=F(0)
    for w,p in distributions(eq,ps,{}):
        # Validate types even if factual conditioning rejects this context.
        if not set(do)<=set(w) or any(type(w[k])!=bool for k in do):return None
        cf=solve(eq,{x:w[x] for x in ps},do)
        if match(w,obs):
            den+=p
            if match(cf,event):num+=p
    if not den:return None
    return result("r34_abduction_action_prediction",f"same exogenous state; factual mass {den}; counterfactual joint mass {num}",num/den,choices,"rate")
