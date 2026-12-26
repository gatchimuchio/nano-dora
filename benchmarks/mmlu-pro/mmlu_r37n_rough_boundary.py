# SPDX-License-Identifier: Apache-2.0
"""Boundary region."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the boundary region",t)
    if not m:return None
    return set_answer(choices,u,{hi-lo},"r37_rough_boundary","upper minus lower")
