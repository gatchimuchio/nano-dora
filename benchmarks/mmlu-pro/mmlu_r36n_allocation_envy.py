# SPDX-License-Identifier: Apache-2.0
"""Envy freedom of the given allocation using each evaluating agent's own values."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_allocation_support import read,value,NAME
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    gs,v,al,t=r
    pairs={(a,b) for a in v for b in v if a!=b and value(v,a,al[b])>value(v,a,al[a])}
    tr="compare own bundle and every other's bundle with the same evaluating agent's additive values"
    if t=="is this allocation envy-free":return bind_bool(choices,not pairs,"r36_allocation_envy_free",tr)
    if t=="how many ordered envy pairs are there":return result("r36_allocation_envy_count",tr,len(pairs),choices)
    m=re.fullmatch(rf"does ({NAME}) envy ({NAME})",t)
    if m and m[1]!=m[2] and set(m.groups())<=set(v):return bind_bool(choices,m.groups() in pairs,"r36_allocation_envy",tr)
