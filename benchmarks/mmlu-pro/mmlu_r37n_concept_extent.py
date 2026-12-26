# SPDX-License-Identifier: Apache-2.0
"""Attribute derivation to object extent."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the extent of attribute set (\{[^{}]*\})",t)
    if not m:return None
    v=extent(names(m[1]),rows,ats)
    return set_answer(choices,os,{v},"r37_concept_extent",repr(sorted(v)))
