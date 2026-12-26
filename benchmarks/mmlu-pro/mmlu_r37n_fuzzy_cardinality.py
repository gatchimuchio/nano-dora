# SPDX-License-Identifier: Apache-2.0
"""Sigma-count fuzzy cardinality."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"what is the sigma-count cardinality of ([a-z][a-z0-9_]*)",t)
    if not m:return None
    return result("r37_fuzzy_cardinality","sum memberships",sum(ds[m[1]]),choices)
