# SPDX-License-Identifier: Apache-2.0
"""Resulting closed-world state after an executable action sequence."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,execution
from mmlu_r35n_logic_support import names
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    m=re.fullmatch(r"what is the final state after (.+)",t)
    if not m:return None
    ex=execution(start,acts,m[1])
    if not ex:return None
    hits=[]
    for i,c in enumerate(choices):
        try:v=names(clean(c))
        except ValueError:continue
        if v==ex[0]:hits.append(i)
    if len(hits)==1:return hits[0],"r36_plan_state_projection","apply complete add/delete lists after each verified precondition",repr(sorted(ex[0]))
