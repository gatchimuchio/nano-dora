# SPDX-License-Identifier: Apache-2.0
"""Time-indexed evaluation of finite past/future temporal formulas."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import formula,bind_bool
from mmlu_r35n_temporal_trace import read,evaluator,OPS
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    n,vs,t=r;run=evaluator(n,vs)
    m=re.fullmatch(r"at position (\d{1,2}),? which formula is (true|false)",t)
    if m and int(m[1])<n:
        k=int(m[1]);vals=[run(formula(clean(c),vs,OPS),k) for c in choices]
        hits=[i for i,v in enumerate(vals) if v==(m[2]=="true")]
        if len(hits)==1:return hits[0],"r35_finite_temporal_point_truth",f"position {k} of {n}; truth {vals}",clean(choices[hits[0]])
    m=re.fullmatch(r"at position (\d{1,2}),? is (.+) true",t)
    if m and int(m[1])<n:return bind_bool(choices,run(formula(m[2],vs,OPS),int(m[1])),"r35_finite_temporal_truth",f"finite trace length {n}; position {m[1]}")
    return None
