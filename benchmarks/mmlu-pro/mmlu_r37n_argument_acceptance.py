# SPDX-License-Identifier: Apache-2.0
"""Skeptical or credulous argument acceptance without vacuity."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"is argument ({NAME}) (skeptically|credulously) accepted under ({SEM}) semantics",t)
    if not m:return None
    ex=extensions(ns,es)
    if m[1] not in ns or not ex[m[3]]:return None
    v=(all if m[2]=="skeptically" else any)(m[1] in s for s in ex[m[3]])
    return bind_bool(choices,v,"r37_argument_acceptance",f"{m[2]} quantification over {len(ex[m[3]])} {m[3]} extensions")
