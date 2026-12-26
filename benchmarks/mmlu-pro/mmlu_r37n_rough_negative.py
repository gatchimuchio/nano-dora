# SPDX-License-Identifier: Apache-2.0
"""Negative region."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the negative region",t)
    if not m:return None
    return set_answer(choices,u,{u-hi},"r37_rough_negative","universe minus upper approximation")
