# SPDX-License-Identifier: Apache-2.0
"""Model checking at a specific state with universal/existential path operators."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import NAME,formula,bind_bool
from mmlu_r35n_ctl import read,evaluator,OPS
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,adj,vs,t=r;run=evaluator(ns,adj,vs)
    m=re.fullmatch(rf"at ({NAME}),? which formula is (true|false)",t)
    if m and m[1] in ns:
        vals=[m[1] in run(formula(clean(c),vs,OPS)) for c in choices]
        hits=[i for i,v in enumerate(vals) if v==(m[2]=="true")]
        if len(hits)==1:return hits[0],"r35_ctl_point_truth",f"fixed-point extensions at {m[1]}: {vals}",clean(choices[hits[0]])
    m=re.fullmatch(rf"at ({NAME}),? is (.+) true",t)
    if m and m[1] in ns:return bind_bool(choices,m[1] in run(formula(m[2],vs,OPS)),"r35_ctl_point_check",f"fixed-point extension for {m[2]}")
    return None
