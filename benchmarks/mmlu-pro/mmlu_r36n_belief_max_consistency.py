# SPDX-License-Identifier: Apache-2.0
"""Maximum-cardinality consistent subsets of labeled premises."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,sets_answer,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r;ns,ws,ms,full=extensions(ps)
    best=max(x.bit_count() for x in ms);valid={x for x in ms if x.bit_count()==best}
    tr="enumerate all valuations; maximize number of satisfied labeled premises"
    if t=="how many premises can be retained consistently":return result("r36_max_consistency_count",tr,best,choices)
    if t=="which labeled subset is maximum-cardinality consistent":return sets_answer(choices,valid,ns,"r36_max_consistency_subset",tr)
