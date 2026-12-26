# SPDX-License-Identifier: Apache-2.0
"""Target belief-plausibility gap."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,a,t=r
    m=re.fullmatch(r"what is the uncertainty gap of (\{[^{}]*\})",t)
    if not m:return None
    s=names(m[1])
    if not s<=f:return None
    return result("r37_evidence_gap","plausibility minus belief",pl(a,s)-bel(a,s),choices,"rate")
