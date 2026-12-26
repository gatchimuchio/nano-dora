# SPDX-License-Identifier: Apache-2.0
"""Pointwise fuzzy subset inclusion."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"is ([a-z][a-z0-9_]*) a fuzzy subset of ([a-z][a-z0-9_]*)",t)
    if not m:return None
    a,b=ds[m[1]],ds[m[2]]
    return bind_bool(choices,all(x<=y for x,y in zip(a,b)),"r37_fuzzy_subset","pointwise membership order")
