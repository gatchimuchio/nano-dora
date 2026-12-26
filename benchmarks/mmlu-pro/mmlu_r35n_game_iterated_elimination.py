# SPDX-License-Identifier: Apache-2.0
"""Simultaneous iterated elimination of strictly dominated pure strategies."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read,pair_choices
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    if t not in ("which action pair survives iterated elimination of strictly dominated pure strategies","how many action pairs survive iterated elimination of strictly dominated pure strategies"):return None
    while True:
        nr={a for a in rs if not any(all(d[x,b][0]>d[a,b][0] for b in cs) for x in rs-{a})}
        nc={b for b in cs if not any(all(d[a,y][1]>d[a,b][1] for a in rs) for y in cs-{b})}
        if nr==rs and nc==cs:break
        rs,cs=nr,nc
    tr="repeatedly remove strategies strictly worse than another remaining pure strategy against every opposing remaining action"
    if t.startswith("how"):return result("r35_game_elimination_count",tr,len(rs)*len(cs),choices)
    return pair_choices(choices,{(a,b) for a in rs for b in cs},"r35_game_elimination",tr)
