# SPDX-License-Identifier: Apache-2.0
"""Truth of arbitrary nested finite first-order formulas."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_first_order import read,formula,evaluate
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    dom,ps,t=r
    if t in ("which formula is true","which formula is false"):
        vs=[evaluate(formula(clean(c),dom,ps),dom,ps) for c in choices]
        hits=[i for i,v in enumerate(vs) if v==t.endswith("true")]
        if len(hits)==1:return hits[0],"r35_first_order_truth",f"evaluate scoped predicate extensions on finite domain; truth values {vs}",clean(choices[hits[0]])
    m=re.fullmatch(r"is (.+) true",t)
    if m:return bind_bool(choices,evaluate(formula(m[1],dom,ps),dom,ps),"r35_first_order_truth","evaluate scoped quantifiers and declared predicate extensions")
