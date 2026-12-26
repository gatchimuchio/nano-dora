# SPDX-License-Identifier: Apache-2.0
"""Weak or strong alpha-cut."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"what is the (weak|strong) alpha-cut of ([a-z][a-z0-9_]*) at ({NUM})",t)
    if not m:return None
    a=F(m[3])
    if not 0<=a<=1:return None
    v=frozenset(x for x,w in zip(u,ds[m[2]]) if (w>=a if m[1]=="weak" else w>a))
    return set_answer(choices,set(u),{v},"r37_fuzzy_alpha_cut","membership threshold respecting strictness")
