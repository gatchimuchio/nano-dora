# SPDX-License-Identifier: Apache-2.0
"""Upper approximation."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the upper approximation",t)
    if not m:return None
    return set_answer(choices,u,{hi},"r37_rough_upper","union of classes meeting target")
