# SPDX-License-Identifier: Apache-2.0
"""Action landmarks: whether every successful plan must use an action."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,optimal,NAME
from mmlu_r35n_logic_support import bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    m=re.fullmatch(rf"is action ({NAME}) necessary in every successful plan",t)
    if not m or m[1] not in acts or optimal(start,p,n,acts) is None:return None
    return bind_bool(choices,optimal(start,p,n,acts,omit={m[1]}) is None,"r36_plan_necessary_action","test reachability with and without named action, preserving other conditions")
