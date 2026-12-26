# SPDX-License-Identifier: Apache-2.0
"""Check feasibility and goal satisfaction of an explicit action sequence."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_planning_support import read,execution,goal
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,start,p,n,acts,t=r
    m=re.fullmatch(r"does the sequence (.+) achieve the goal",t)
    if m:
        ex=execution(start,acts,m[1])
        return bind_bool(choices,bool(ex and goal(ex[0],p,n)),"r36_plan_sequence_verify","execute each named action with full precondition and goal checks")
    m=re.fullmatch(r"what is the cost of the executable sequence (.+)",t)
    if m:
        ex=execution(start,acts,m[1])
        if ex:return result("r36_plan_sequence_cost","sum exact costs along executable named sequence",ex[1],choices)
    if t=="which sequence achieves the goal":
        hits=[]
        for i,c in enumerate(choices):
            ex=execution(start,acts,clean(c))
            if ex and goal(ex[0],p,n):hits.append(i)
        if len(hits)==1:return hits[0],"r36_plan_sequence_select","verify each action sequence against complete preconditions/effects and goal",clean(choices[hits[0]])
