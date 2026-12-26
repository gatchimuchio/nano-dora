# SPDX-License-Identifier: Apache-2.0
"""Proportional fair share and count of agents receiving it."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_allocation_support import read,value
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    gs,v,al,t=r;vs={a for a in v if len(v)*value(v,a,al[a])>=sum(v[a].values())}
    tr="compare each own bundle's value to that agent's total goods value divided by number of agents"
    if t=="is this allocation proportional":return bind_bool(choices,len(vs)==len(v),"r36_allocation_proportional",tr)
    if t=="how many agents receive at least their proportional share":return result("r36_allocation_proportional_count",tr,len(vs),choices)
