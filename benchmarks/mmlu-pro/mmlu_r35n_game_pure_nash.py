# SPDX-License-Identifier: Apache-2.0
"""Pure Nash equilibria via complete unilateral-deviation comparison."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read,pair_choices
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    ne={(a,b) for a,b in d if all(d[a,b][0]>=d[x,b][0] for x in rs) and all(d[a,b][1]>=d[a,y][1] for y in cs)}
    tr="no player can improve payoff by changing only their own pure strategy"
    if t in ("which action pair is a pure nash equilibrium","which pair is a pure nash equilibrium"):
        return pair_choices(choices,ne,"r35_game_pure_nash",tr)
    if t=="how many pure nash equilibria are there":return result("r35_game_pure_nash_count",tr,len(ne),choices)
