# SPDX-License-Identifier: Apache-2.0
"""Lower probability belief."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,a,t=r
    m=re.fullmatch(r"what is the belief of (\{[^{}]*\})",t)
    if not m:return None
    s=names(m[1])
    if not s<=f:return None
    return result("r37_evidence_belief","sum mass of subsets of target",bel(a,s),choices,"rate")
