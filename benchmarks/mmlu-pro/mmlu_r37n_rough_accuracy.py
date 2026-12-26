# SPDX-License-Identifier: Apache-2.0
"""Approximation accuracy."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the approximation accuracy",t)
    if not m:return None
    if not hi:return None
    return result("r37_rough_accuracy","lower cardinality divided by upper cardinality",F(len(lo),len(hi)),choices,"rate")
