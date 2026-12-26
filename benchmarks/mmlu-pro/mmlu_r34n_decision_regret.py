# SPDX-License-Identifier: Apache-2.0
"""Minimax regret for complete payoff tables."""
import re
from mmlu_r34n_decision_tables import parse,bind_action
from mmlu_r34n_dag import N
from mmlu_r34n_constraints import guarded
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=parse(q)
    if not r:return None
    states,rows,ps,t=r
    best=tuple(map(max,zip(*rows.values())))
    vs={n:max(a-b for a,b in zip(best,row)) for n,row in rows.items()}
    if t in ("which action minimizes maximum regret","which action is selected by minimax regret"):
        return bind_action(choices,rows,vs,"min","r34_minimax_regret","statewise optimal payoff less chosen payoff")
    m=re.fullmatch(rf"(?:what is|find) (?:the )?maximum regret of ({N})",t)
    if m and m[1] in vs:return result("r34_maximum_regret",f"statewise maxima {best}; payoff {rows[m[1]]}",vs[m[1]],choices)
    return None
