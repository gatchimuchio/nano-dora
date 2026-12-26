# SPDX-License-Identifier: Apache-2.0
"""Upper probability plausibility."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,a,t=r
    m=re.fullmatch(r"what is the plausibility of (\{[^{}]*\})",t)
    if not m:return None
    s=names(m[1])
    if not s<=f:return None
    return result("r37_evidence_plausibility","sum mass overlapping target",pl(a,s),choices,"rate")
