# SPDX-License-Identifier: Apache-2.0
"""Possible first actions among minimum-length or minimum-cost goal plans."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,optimal
from mmlu_r35n_logic_support import bind_text
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    if t not in ("which action can start a shortest plan","which action can start a minimum-cost plan"):return None
    o=optimal(start,p,n,acts,"minimum-cost" in t)
    if o:return bind_text(choices,o[2],"r36_plan_first_action","track first action identities across every optimal predecessor path")
