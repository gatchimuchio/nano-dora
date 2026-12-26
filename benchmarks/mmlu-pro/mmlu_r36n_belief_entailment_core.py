# SPDX-License-Identifier: Apache-2.0
"""Minimum nonvacuous labeled support for a stated conclusion."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,target,truth,sets_answer,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r
    m=re.fullmatch(r"(which is a minimum-cardinality consistent support for|what is the minimum cardinality of a consistent support for) (.+)",t)
    if not m:return None
    ns,ws,ms,full=extensions(ps);f=target(m[2],ps)
    bad={x for w,x in zip(ws,ms) if not truth(f,w)};sat=set(ms)
    for i in range(len(ns)):
        sat|={x&~(1<<i) for x in sat}
        bad|={x&~(1<<i) for x in bad}
    valid=sat-bad
    if not valid:return None
    n=min(x.bit_count() for x in valid);valid={x for x in valid if x.bit_count()==n}
    tr="retain jointly satisfiable subsets with no countermodel for the target conclusion"
    if m[1].startswith("what"):return result("r36_entailment_core_count",tr,n,choices)
    return sets_answer(choices,valid,ns,"r36_entailment_core_subset",tr)
