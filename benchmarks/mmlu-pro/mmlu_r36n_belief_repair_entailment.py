# SPDX-License-Identifier: Apache-2.0
"""Skeptical/credulous inference over explicit maximal consistent repairs."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,maximal_masks,target,truth,bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r
    m=re.fullmatch(r"is (.+) entailed by (every|some) inclusion-maximal consistent subset",t)
    if not m:return None
    ns,ws,ms,_=extensions(ps);f=target(m[1],ps);rep=maximal_masks(ms)
    vs=[all(truth(f,w) for w,x in zip(ws,ms) if x==k) for k in rep]
    return bind_bool(choices,all(vs) if m[2]=="every" else any(vs),"r36_repair_entailment","check target in every valuation of each inclusion-maximal consistent repair")
