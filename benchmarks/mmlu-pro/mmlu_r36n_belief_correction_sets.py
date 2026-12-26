# SPDX-License-Identifier: Apache-2.0
"""Minimum-cardinality premise deletion restoring consistency."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,sets_answer,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r;ns,ws,ms,full=extensions(ps)
    best=max(x.bit_count() for x in ms);valid={full^x for x in ms if x.bit_count()==best}
    tr="complement of maximum-cardinality satisfiable premise extensions"
    if t=="what is the minimum number of premises to delete for consistency":return result("r36_min_correction_count",tr,len(ns)-best,choices)
    if t=="which labeled subset is a minimum-cardinality correction set":return sets_answer(choices,valid,ns,"r36_min_correction_subset",tr)
