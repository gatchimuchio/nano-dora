# SPDX-License-Identifier: Apache-2.0
"""Pignistic singleton probability."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,a,t=r
    m=re.fullmatch(r"what is the pignistic probability of ([a-z][a-z0-9_]*)",t)
    if not m:return None
    if m[1] not in f:return None
    return result("r37_evidence_pignistic","uniform distribution of each focal mass among its members",pignistic(a,m[1]),choices,"rate")
