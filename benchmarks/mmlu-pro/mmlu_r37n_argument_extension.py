# SPDX-License-Identifier: Apache-2.0
"""Verify exact extension membership."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"which (?:set is an?|is an?) ({SEM}) extension",t)
    if not m:return None
    ex=extensions(ns,es)
    return set_answer(choices,ns,ex[m[1]],"r37_argument_extension",f"all exact {m[1]} extensions: {sorted(map(sorted,ex[m[1]]))}")
