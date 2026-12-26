# SPDX-License-Identifier: Apache-2.0
"""Pointwise modal truth over a declared Kripke frame."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import NAME,formula,bind_bool
from mmlu_r35n_kripke import read,evaluator,OPS
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,vs,t=r;run=evaluator(ns,es,vs)
    m=re.fullmatch(rf"at ({NAME}),? which formula is (true|false)",t)
    if m and m[1] in ns:
        vals=[run(formula(clean(c),vs,OPS),m[1]) for c in choices]
        hits=[i for i,v in enumerate(vals) if v==(m[2]=="true")]
        if len(hits)==1:return hits[0],"r35_kripke_point_truth",f"world {m[1]}; truth {vals}",clean(choices[hits[0]])
    m=re.fullmatch(rf"at ({NAME}),? is (.+) true",t)
    if m and m[1] in ns:
        return bind_bool(choices,run(formula(m[2],vs,OPS),m[1]),"r35_kripke_truth",f"world {m[1]}; formula {m[2]}")
    return None
