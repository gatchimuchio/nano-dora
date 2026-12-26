# SPDX-License-Identifier: Apache-2.0
"""Object derivation to attribute intent."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the intent of object set (\{[^{}]*\})",t)
    if not m:return None
    v=intent(names(m[1]),rows,ats)
    return set_answer(choices,ats,{v},"r37_concept_intent",repr(sorted(v)))
