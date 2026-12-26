# SPDX-License-Identifier: Apache-2.0
"""Inclusion-maximal, not maximum-cardinality, consistent subsets."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,sets_answer,maximal_masks,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r;ns,ws,ms,full=extensions(ps);valid=maximal_masks(ms)
    tr="retain satisfiable subsets not strictly included in another satisfiable subset"
    if t=="how many inclusion-maximal consistent subsets exist":return result("r36_inclusion_repair_count",tr,len(valid),choices)
    if t=="which is an inclusion-maximal consistent subset":return sets_answer(choices,valid,ns,"r36_inclusion_repair_subset",tr)
