# SPDX-License-Identifier: Apache-2.0
"""Lower approximation."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the lower approximation",t)
    if not m:return None
    return set_answer(choices,u,{lo},"r37_rough_lower","union of classes contained in target")
