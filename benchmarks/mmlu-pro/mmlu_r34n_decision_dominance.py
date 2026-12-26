# SPDX-License-Identifier: Apache-2.0
"""Distinct strict and weak dominance and Pareto-frontier decisions."""
from mmlu_r34n_decision_tables import parse
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=parse(q)
    if not r:return None
    states,rows,ps,t=r
    if t not in ("which action is strictly dominated","which action is weakly dominated","which action is on the pareto frontier","how many actions are on the pareto frontier"):return None
    def dominates(a,b):
        p=tuple(zip(a,b))
        return all(x>y for x,y in p) if t=="which action is strictly dominated" else all(x>=y for x,y in p) and any(x>y for x,y in p)
    ds=set(n for n,a in rows.items() if any(dominates(b,a) for k,b in rows.items() if k!=n))
    if "pareto frontier" in t:ds=set(rows)-ds
    if t.startswith("how many"):return result("r34_pareto_front_count",f"nondominated actions {sorted(ds)}",len(ds),choices)
    hits=[i for i,c in enumerate(choices) if clean(c) in ds]
    if len(hits)==1:return hits[0],"r34_payoff_dominance",f"{t}; qualified actions {sorted(ds)}",clean(choices[hits[0]])
    return None
