# SPDX-License-Identifier: Apache-2.0
"""Joint distribution of binary potential outcomes under paired interventions."""
import re
from fractions import Fraction as F
from mmlu_r33n_causal_population import read,distributions
from mmlu_structural_counterfactual import solve,NAME
from mmlu_model_support import result
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    eq,ps,t=r
    m=re.fullmatch(rf"(?:find|calculate|what is) (?:the )?probability that ({NAME}) (?:would be|is) (true|false) under do\(({NAME})=true\) and (true|false) under do\(\3=false\)",t)
    if not m or m[1]==m[3]:return None
    y,x=m[1],m[3];want=(m[2]=="true",m[4]=="true");v=F(0)
    for w,p in distributions(eq,ps,{}):
        if x not in w or y not in w or type(w[x])!=bool or type(w[y])!=bool:return None
        ctx={k:w[k] for k in ps}
        a=solve(eq,ctx,{x:True})[y];b=solve(eq,ctx,{x:False})[y]
        if (a,b)==want:v+=p
    return result("r34_potential_outcome_joint",f"paired interventions on {x}; shared exogenous context; outcome pair {want}",v,choices,"rate")
