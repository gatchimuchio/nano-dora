# SPDX-License-Identifier: Apache-2.0
"""Pure maximum-total-payoff outcomes."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read,pair_choices
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    best=max(sum(v) for v in d.values());tr="maximize sum of the two player payoffs over declared pure action pairs"
    if t=="what is the maximum total payoff":return result("r35_game_welfare_value",tr,best,choices)
    if t=="which action pair maximizes total payoff":return pair_choices(choices,{k for k,v in d.items() if sum(v)==best},"r35_game_welfare",tr)
