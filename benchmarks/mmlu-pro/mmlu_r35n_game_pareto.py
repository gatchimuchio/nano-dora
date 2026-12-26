# SPDX-License-Identifier: Apache-2.0
"""Pareto-efficient pure outcomes, with weak improvements and at least one strict improvement."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read,pair_choices
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    if t not in ("which action pair is pareto efficient","how many action pairs are pareto efficient"):return None
    nd={k for k,v in d.items() if not any(w!=v and w[0]>=v[0] and w[1]>=v[1] for w in d.values())}
    tr="retain pure outcomes not weakly improved for both players and strictly improved for at least one"
    if t.startswith("how"):return result("r35_game_pareto_count",tr,len(nd),choices)
    return pair_choices(choices,nd,"r35_game_pareto",tr)
