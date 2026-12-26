# SPDX-License-Identifier: Apache-2.0
"""Association-rule combined support fraction."""
from mmlu_r37n_concept_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    os,ats,rows,t=r
    m=re.fullmatch(r"what is the support fraction of attribute set (\{[^{}]*\})",t)
    if not m:return None
    return result("r37_concept_support","count objects satisfying all attributes / all objects",F(len(extent(names(m[1]),rows,ats)),len(os)),choices,"rate")
