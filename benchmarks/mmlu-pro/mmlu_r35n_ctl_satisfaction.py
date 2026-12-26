# SPDX-License-Identifier: Apache-2.0
"""Complete CTL satisfying-state extension, independent of offered alternatives."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import formula,names
from mmlu_r35n_ctl import read,evaluator,OPS
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,adj,vs,t=r;m=re.fullmatch(r"(what states satisfy|how many states satisfy) (.+)",t)
    if not m:return None
    xs=evaluator(ns,adj,vs)(formula(m[2],vs,OPS))
    if m[1].startswith("how many"):return result("r35_ctl_support_count",f"fixed-point states {sorted(xs)}",len(xs),choices)
    hits=[i for i,c in enumerate(choices) if names(clean(c))==xs]
    if len(hits)==1:return hits[0],"r35_ctl_support_set",f"complete fixed-point support {sorted(xs)}",repr(sorted(xs))
    return None
