# SPDX-License-Identifier: Apache-2.0
"""Exact implication under all incidence rows."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"does attribute set (\{[^{}]*\}) imply (\{[^{}]*\})",t)
    if not m:return None
    a,b=map(names,m.groups())
    if not b<=ats:return None
    return bind_bool(choices,b<=closure(a,rows,ats),"r37_concept_implication","subset of Galois closure")
