# SPDX-License-Identifier: Apache-2.0
"""Exact interventions over independent explicitly distributed binary contexts."""
from fractions import Fraction as F
from itertools import product
import re
from mmlu_model_support import clean,result
from mmlu_structural_counterfactual import NAME,_bindings,solve
def read(q):
    m=re.fullmatch(r"(?:structural causal model|binary structural model)\s*:\s*(.+?)[.;]\s*independent binary exogenous probabilities\s*:\s*(.+)[.;]\s*(.+)",clean(q))
    if not m:return None
    eq=_bindings(m[1],True);ps=_bindings(m[2])
    if not 1<=len(ps)<=10 or set(eq)&set(ps) or any(type(p)!=F or not 0<=p<=1 for p in ps.values()):return None
    return eq,ps,m[3]
def distributions(eq,ps,intervention):
    keys=tuple(sorted(ps))
    for bits in product((False,True),repeat=len(keys)):
        w=F(1);ctx=dict(zip(keys,bits))
        for k,v in ctx.items():w*=ps[k] if v else 1-ps[k]
        world=solve(eq,ctx,intervention)
        yield world,w
def expected(eq,ps,intervention,target):
    if target not in set(eq)|set(ps):raise ValueError("unknown outcome")
    ans=F(0)
    for world,w in distributions(eq,ps,intervention):
        if type(world[target])!=bool:raise ValueError("binary outcome required")
        ans+=w*int(world[target])
    return ans
def infer(q,choices):
    try:
        obs=read(q)
        if not obs:return None
        eq,ps,t=obs
        m=re.fullmatch(rf"(?:find|calculate|what is) (?:the )?probability (?:that |of )?({NAME})\s*=\s*(true|false) under do\((.+)\)",t)
        if m:
            interv=_bindings(m[3])
            if any(type(v)!=bool for v in interv.values()):return None
            p=expected(eq,ps,interv,m[1]);v=p if m[2]=="true" else 1-p
            return result("r33_interventional_population_probability",f"all {2**len(ps)} contexts; do({interv})",v,choices,"rate")
        m=re.fullmatch(rf"(?:find|calculate|what is) (?:the )?(?:average causal effect|risk difference) of ({NAME}) on ({NAME})(?: \(true minus false\))?",t)
        if m and m[1]!=m[2]:
            a=expected(eq,ps,{m[1]:True},m[2]);b=expected(eq,ps,{m[1]:False},m[2])
            return result("r33_population_risk_difference",f"intervention expectations {a} - {b}",a-b,choices,"rate")
    except (ValueError,ArithmeticError,TypeError,KeyError,SyntaxError):return None
    return None
