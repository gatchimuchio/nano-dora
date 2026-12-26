# SPDX-License-Identifier: Apache-2.0
"""Maximin normalized utility across criteria (balanced performance)."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,normalized,winner
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    if t not in ("which alternative maximizes its worst range-normalized criterion","what is the best worst range-normalized criterion value"):return None
    sc={a:min(v) for a,v in normalized(dirs,ds).items()};tr="maximize minimum observed-range normalized criterion score"
    if t.startswith("which"):return winner(choices,sc,"r36_criteria_balanced",tr)
    return result("r36_criteria_balanced_value",tr,max(sc.values()),choices)
