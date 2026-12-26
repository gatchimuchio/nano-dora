# SPDX-License-Identifier: Apache-2.0
"""Observational conditioning, distinct from intervention."""
from fractions import Fraction as F
import re
from mmlu_r33n_causal_population import read,distributions
from mmlu_structural_counterfactual import NAME,_bindings
from mmlu_model_support import result
from mmlu_r34n_constraints import guarded
def binary_literals(s):
    x=_bindings(s)
    if any(type(v)!=bool for v in x.values()):raise ValueError("only binary observation")
    return x
def match(w,x):
    if not set(x)<=set(w) or any(type(w[k])!=bool for k in x):raise ValueError("observation domain")
    return all(w[k]==v for k,v in x.items())
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    eq,ps,t=r
    m=re.fullmatch(rf"(?:find|calculate|what is) (?:the )?observational probability of (.+) given (.+)",t)
    if not m:return None
    event=binary_literals(m[1]);obs=binary_literals(m[2]);num=den=F(0)
    for w,p in distributions(eq,ps,{}):
        if match(w,obs):
            den+=p
            if match(w,event):num+=p
    if not den:return None
    return result("r34_observational_conditioning",f"joint mass {num}; conditioning mass {den}",num/den,choices,"rate")
