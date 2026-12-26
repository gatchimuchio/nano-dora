# SPDX-License-Identifier: Apache-2.0
"""Concept lattice meet defined on intents."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the intent of the meet of concepts with intents (\{[^{}]*\}) and (\{[^{}]*\})",t)
    if not m:return None
    a,b=map(names,m.groups())
    if closure(a,rows,ats)!=a or closure(b,rows,ats)!=b:return None
    v=closure(a|b,rows,ats)
    return set_answer(choices,ats,{v},"r37_concept_meet","closure of union of closed intents")
