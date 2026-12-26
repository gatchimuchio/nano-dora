# SPDX-License-Identifier: Apache-2.0
"""Exact reachability under complete action model."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,optimal,search
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    if t=="is the goal reachable":return bind_bool(choices,optimal(start,p,n,acts) is not None,"r36_plan_reachability","enumerate reachable states under grounded preconditions and effects")
    if t=="how many distinct states are reachable":
        d,_,_=search(start,acts)
        return result("r36_plan_reachable_count","enumerate all reachable states from given initial assignment",len(d),choices)
