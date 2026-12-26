# SPDX-License-Identifier: Apache-2.0
"""Determine whether removing a premise destroys nonvacuous entailment."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,target,truth,bind_bool,NAME
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r
    m=re.fullmatch(rf"is premise ({NAME}) necessary for entailing (.+)",t)
    if not m or m[1] not in ps:return None
    ns,ws,ms,full=extensions(ps);f=target(m[2],ps)
    old=[truth(f,w) for w,x in zip(ws,ms) if x==full]
    if not old or not all(old):return None
    cut=full^(1<<ns.index(m[1]));new=[truth(f,w) for w,x in zip(ws,ms) if (x&cut)==cut]
    return bind_bool(choices,not all(new),"r36_essential_premise","verify original consistent entailment and find countermodels after deleting named premise")
