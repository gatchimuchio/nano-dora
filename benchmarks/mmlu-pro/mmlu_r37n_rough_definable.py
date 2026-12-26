# SPDX-License-Identifier: Apache-2.0
"""Definability of a set."""
from mmlu_r37n_rough_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,x,p,lo,hi,t=r
    m=re.fullmatch(r"is the target exactly definable",t)
    if not m:return None
    return bind_bool(choices,lo==hi,"r37_rough_definable","equal lower and upper approximations")
