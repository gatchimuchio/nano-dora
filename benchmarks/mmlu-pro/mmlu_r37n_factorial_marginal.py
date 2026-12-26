# SPDX-License-Identifier: Apache-2.0
"""Marginal cell mean at a factor level."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the marginal mean for ([a-z][a-z0-9_]*)=([+-])",t)
    if not m:return None
    if m[1] not in f:return None
    rows=[v for k,v in c.items() if k[f.index(m[1])]==m[2]]
    v=sum(rows)/len(rows)
    return result("r37_factorial_marginal","Marginal cell mean at a factor level",v,choices)
