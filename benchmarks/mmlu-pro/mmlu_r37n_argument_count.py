# SPDX-License-Identifier: Apache-2.0
"""Count extension sets."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"how many ({SEM}) extensions? (?:exist|are there)",t)
    if not m:return None
    ex=extensions(ns,es)
    return result("r37_argument_count",f"{m[1]} extension count from exhaustive attack-defense sets",len(ex[m[1]]),choices)
