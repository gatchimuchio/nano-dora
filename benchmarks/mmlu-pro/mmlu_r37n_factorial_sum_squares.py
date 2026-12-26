# SPDX-License-Identifier: Apache-2.0
"""Exact treatment factorial effect sum of squares."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the treatment sum of squares for ([a-z][a-z0-9_, ]*)",t)
    if not m:return None
    v=n*contrast(f,c,m[1])**2/len(c)
    return result("r37_factorial_sum_squares","Exact treatment factorial effect sum of squares",v,choices)
