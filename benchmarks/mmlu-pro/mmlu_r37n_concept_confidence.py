# SPDX-License-Identifier: Apache-2.0
"""Association-rule confidence in finite context."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the confidence of attribute rule (\{[^{}]*\}) -> (\{[^{}]*\})",t)
    if not m:return None
    a,b=map(names,m.groups());den=len(extent(a,rows,ats))
    if not den:return None
    return result("r37_concept_confidence","empirical conditional support",F(len(extent(a|b,rows,ats)),den),choices,"rate")
