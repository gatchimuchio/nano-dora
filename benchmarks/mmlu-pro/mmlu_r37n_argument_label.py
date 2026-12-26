# SPDX-License-Identifier: Apache-2.0
"""Grounded or stable extension labels."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"what is the label of argument ({NAME}) in the grounded labeling",t)
    if not m:return None
    ex=extensions(ns,es)
    if m[1] not in ns or len(ex["grounded"])!=1:return None
    s=next(iter(ex["grounded"]));att={b for a,b in es if a in s}
    v="in" if m[1] in s else "out" if m[1] in att else "undecided"
    from mmlu_r35n_logic_support import bind_text
    return bind_text(choices,{v},"r37_argument_grounded_label",f"grounded accepted={sorted(s)}; attacked={sorted(att)}")
