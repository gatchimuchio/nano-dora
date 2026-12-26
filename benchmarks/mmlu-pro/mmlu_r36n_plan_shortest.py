# SPDX-License-Identifier: Apache-2.0
"""Shortest plan length and optimal-path count."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,optimal
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    if t not in ("what is the shortest plan length","how many shortest plans achieve the goal"):return None
    o=optimal(start,p,n,acts)
    if o:return result("r36_plan_shortest","unit-action-cost exploration of all reachable states",o[0] if t.startswith("what") else o[1],choices)
