# SPDX-License-Identifier: Apache-2.0
"""Minimum exact accumulated cost and number of equally cheap plans."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,optimal
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    if t not in ("what is the minimum plan cost","how many minimum-cost plans achieve the goal"):return None
    o=optimal(start,p,n,acts,True)
    if o:return result("r36_plan_min_cost","Dijkstra search with exact positive action costs",o[0] if t.startswith("what") else o[1],choices)
