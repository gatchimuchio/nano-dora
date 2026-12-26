# SPDX-License-Identifier: Apache-2.0
"""Exact likelihood of the full observed sequence."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_hmm_support import read,forward
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,sy,p,a,b,xs,t=r
    if t!="what is the observation sequence likelihood":return None
    return result("r36_hmm_likelihood","forward probability recursion, sum terminal state masses",sum(forward(p,a,b,xs)[-1]),choices,"rate")
