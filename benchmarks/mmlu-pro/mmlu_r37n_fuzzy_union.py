# SPDX-License-Identifier: Apache-2.0
"""Explicit max/probabilistic-sum fuzzy union."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"what is the (maximum|probabilistic sum) union membership vector of ([a-z][a-z0-9_]*) and ([a-z][a-z0-9_]*)",t)
    if not m:return None
    a,b=ds[m[2]],ds[m[3]]
    v=tuple(max(x,y) if m[1]=="maximum" else x+y-x*y for x,y in zip(a,b))
    return vector_result("r37_fuzzy_union","pointwise declared t-conorm",v,choices)
