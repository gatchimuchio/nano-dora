# SPDX-License-Identifier: Apache-2.0
"""Rough membership under one equivalence class."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"what is the rough membership of ([a-z][a-z0-9_]*)",t)
    if not m:return None
    if m[1] not in u:return None
    c=next(c for c in p if m[1] in c)
    return result("r37_rough_membership","fraction of equivalence class included in target",F(len(c&x),len(c)),choices,"rate")
