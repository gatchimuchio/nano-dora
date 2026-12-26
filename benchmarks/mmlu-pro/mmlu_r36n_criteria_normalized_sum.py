# SPDX-License-Identifier: Apache-2.0
"""Additive utility after explicit observed-range normalization."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,normalized,weights,winner,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(rf"range-normalized weights=\(([^()]+)\); (which alternative maximizes normalized utility|what is the normalized utility of ({NAME}))",t)
    if not m:return None
    w=weights(m[1],len(cs));z=normalized(dirs,ds);sc={a:sum(x*y for x,y in zip(v,w)) for a,v in z.items()}
    tr="orient criteria, normalize to observed min/max, and sum declared weights times normalized values"
    if m[2].startswith("which"):return winner(choices,sc,"r36_criteria_normalized_sum",tr)
    if m[3] in sc:return result("r36_criteria_normalized_score",tr,sc[m[3]],choices)
