# SPDX-License-Identifier: Apache-2.0
"""Pointwise nested knowledge, common knowledge and distributed knowledge."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import NAME,formula,bind_bool
from mmlu_r35n_epistemic import read,evaluator,OPS
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,rels,vs,t=r;run=evaluator(ns,rels,vs)
    m=re.fullmatch(rf"at ({NAME}),? which formula is (true|false)",t)
    if m and m[1] in ns:
        vals=[run(formula(clean(c),vs,OPS,rels),m[1]) for c in choices]
        hits=[i for i,v in enumerate(vals) if v==(m[2]=="true")]
        if len(hits)==1:return hits[0],"r35_epistemic_point_truth",f"equivalence classes at {m[1]}; formula truths {vals}",clean(choices[hits[0]])
    m=re.fullmatch(rf"at ({NAME}),? is (.+) true",t)
    if m and m[1] in ns:return bind_bool(choices,run(formula(m[2],vs,OPS,rels),m[1]),"r35_epistemic_truth",f"world {m[1]}; {m[2]}")
    return None
