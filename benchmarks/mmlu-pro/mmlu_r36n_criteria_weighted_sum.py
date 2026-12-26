# SPDX-License-Identifier: Apache-2.0
"""Weighted sum of explicitly commensurate directed measurements."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,oriented,weights,winner,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(rf"raw commensurate utility weights=\(([^()]+)\); (which alternative maximizes weighted utility|what is the weighted utility of ({NAME}))",t)
    if not m:return None
    ws=weights(m[1],len(cs));z=oriented(dirs,ds);sc={a:sum(x*w for x,w in zip(v,ws)) for a,v in z.items()}
    tr="weighted sum of explicitly commensurate signed criterion values"
    if m[2].startswith("which"):return winner(choices,sc,"r36_criteria_weighted_sum",tr)
    if m[3] in sc:return result("r36_criteria_weighted_score",tr,sc[m[3]],choices)
