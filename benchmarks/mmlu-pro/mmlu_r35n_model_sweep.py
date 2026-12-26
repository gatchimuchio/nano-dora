# SPDX-License-Identifier: Apache-2.0
"""Exact discrete sensitivity over an explicitly specified input domain."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_model_composition import evaluate
from mmlu_r35n_logic_support import bind_text
from mmlu_model_support import number,result
@guarded
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Model sweep: (.+?)\. Domain of @x=\{([^{}]+)\}\. (.+)",q,re.I)
    if not m or m[1].count("@x")!=1:return None
    xs=tuple(sorted(number(x.strip()) for x in m[2].split(",")))
    if not 2<=len(xs)<=30 or len(xs)!=len(set(xs)):return None
    out,vs=evaluate([m[1].replace("@x",str(x)) for x in xs])
    tr=f"same exact law on finite input domain; {tuple(zip(xs,vs))}";t=m[3].lower()
    if t=="find the maximum output":return result("r35_model_sweep_max",tr,max(vs),choices,out.kind,units=out.units)
    if t=="find the minimum output":return result("r35_model_sweep_min",tr,min(vs),choices,out.kind,units=out.units)
    if t=="find @x maximizing output":
        hits=[x for x,v in zip(xs,vs) if v==max(vs)]
        if len(hits)==1:return result("r35_model_sweep_argmax",tr,hits[0],choices)
    if t=="which describes the output as @x increases":
        if all(a==b for a,b in zip(vs,vs[1:])):label="constant"
        elif all(a<b for a,b in zip(vs,vs[1:])):label="strictly increasing"
        elif all(a>b for a,b in zip(vs,vs[1:])):label="strictly decreasing"
        elif all(a<=b for a,b in zip(vs,vs[1:])):label="nondecreasing but not strictly increasing"
        elif all(a>=b for a,b in zip(vs,vs[1:])):label="nonincreasing but not strictly decreasing"
        else:label="nonmonotonic"
        return bind_text(choices,{label},"r35_model_sweep_monotonicity",tr)
