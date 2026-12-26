# SPDX-License-Identifier: Apache-2.0
"""Pareto frontier of explicit alternatives with independently oriented criteria."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,oriented,dominates,NAME
from mmlu_r35n_logic_support import bind_bool,bind_text,names
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r;z=oriented(dirs,ds)
    front={a for a,v in z.items() if not any(dominates(x,v) for k,x in z.items() if k!=a)}
    tr="retain alternatives with no other weakly better on all and strictly better on any oriented criterion"
    if t=="how many alternatives are pareto efficient":return result("r36_criteria_pareto_count",tr,len(front),choices)
    if t=="which alternative is pareto efficient":return bind_text(choices,front,"r36_criteria_pareto",tr)
    if t=="what is the pareto frontier":
        hits=[]
        for i,c in enumerate(choices):
            try:v=names(clean(c))
            except ValueError:continue
            if v==front:hits.append(i)
        if len(hits)==1:return hits[0],"r36_criteria_pareto_front",tr,repr(sorted(front))
    m=re.fullmatch(rf"does ({NAME}) pareto dominate ({NAME})",t)
    if m and set(m.groups())<=set(z):return bind_bool(choices,dominates(z[m[1]],z[m[2]]),"r36_criteria_dominance",tr)
