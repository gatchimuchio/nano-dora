# SPDX-License-Identifier: Apache-2.0
"""Count complete satisfying assignments under explicit constraints."""
from mmlu_r34n_constraints import source,guarded,test
from mmlu_model_support import result
import re
@guarded
def infer(q,choices):
    s=source(q)
    if s is None:return None
    ds,ws,t=s
    if t in ("how many solutions are there","how many assignments satisfy the constraints","count the satisfying assignments"):
        return result("r34_csp_count",f"{len(ws)} complete assignments",len(ws),choices)
    m=re.fullmatch(r"how many solutions also satisfy (.+)",t)
    if m:
        f=test(m[1],set(ds))
        if f:return result("r34_csp_conditional_count",f"{len(ws)} admissible worlds; additional predicate {m[1]}",sum(f(w) for w in ws),choices)
    return None
