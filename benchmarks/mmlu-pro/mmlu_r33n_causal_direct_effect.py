# SPDX-License-Identifier: Apache-2.0
"""Controlled direct and total effects, holding specified context fixed."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,result
from mmlu_structural_counterfactual import NAME,_bindings,solve
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"(?:structural causal model|structural equations)\s*:\s*(.+?)[.;]\s*(?:fixed context|exogenous context|context)\s*:\s*(.+?)[.;]\s*(?:find|calculate|what is) (?:the )?(total effect|controlled direct effect) on ({NAME}) of changing ({NAME}) from ([+-]?\d+(?:\.\d+)?) to ([+-]?\d+(?:\.\d+)?)(?: holding (.+) fixed)?",q)
    if not m:return None
    try:
        eq=_bindings(m[1],True);ctx=_bindings(m[2]);mode,target,src,low,high,mediator=m.groups()[2:]
        if target==src or target not in eq or src not in set(eq)|set(ctx) or F(low)==F(high):return None
        hold=_bindings(mediator) if mediator else {}
        if mode=="controlled direct effect" and not hold:return None
        if (mode=="total effect" and hold) or src in hold or target in hold or not set(hold)<=set(eq):return None
        a=solve(eq,ctx,{**hold,src:F(low)})[target];b=solve(eq,ctx,{**hold,src:F(high)})[target]
        if type(a)!=F or type(b)!=F:return None
        return result("r33_controlled_effect",f"{mode}; fixed context {ctx}; held {hold}; {b}-{a}",b-a,choices)
    except (ValueError,ArithmeticError,TypeError,KeyError,SyntaxError):return None
