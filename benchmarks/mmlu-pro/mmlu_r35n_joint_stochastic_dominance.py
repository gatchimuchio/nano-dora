# SPDX-License-Identifier: Apache-2.0
"""First-order stochastic dominance on finite marginal supports."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_joint_distribution import read,mass
from mmlu_r35n_logic_support import NAME,bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,rows,t=r
    m=re.fullmatch(rf"does ({NAME}) weakly first-order stochastically dominate ({NAME})",t)
    if not m or not set(m.groups())<=set(ns):return None
    a,b=m.groups();support={e[a] for e,w in rows}|{e[b] for e,w in rows}
    v=all(mass(rows,lambda e:e[a]<=x)<=mass(rows,lambda e:e[b]<=x) for x in support)
    return bind_bool(choices,v,"r35_joint_stochastic_dominance","compare exact marginal CDF at every combined support breakpoint")
