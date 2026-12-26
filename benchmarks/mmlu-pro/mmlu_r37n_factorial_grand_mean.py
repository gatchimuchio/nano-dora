# SPDX-License-Identifier: Apache-2.0
"""Grand mean over complete balanced cells."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the grand mean",t)
    if not m:return None
    v=sum(c.values())/len(c)
    return result("r37_factorial_grand_mean","Grand mean over complete balanced cells",v,choices)
