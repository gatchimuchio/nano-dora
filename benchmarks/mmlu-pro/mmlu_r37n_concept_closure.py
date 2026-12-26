# SPDX-License-Identifier: Apache-2.0
"""Closed attribute set from Galois connection."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the closure of attribute set (\{[^{}]*\})",t)
    if not m:return None
    v=closure(names(m[1]),rows,ats)
    return set_answer(choices,ats,{v},"r37_concept_closure",repr(sorted(v)))
