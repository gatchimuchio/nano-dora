# SPDX-License-Identifier: Apache-2.0
"""Standard fuzzy complement."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"what is the standard complement membership vector of ([a-z][a-z0-9_]*)",t)
    if not m:return None
    v=tuple(1-x for x in ds[m[1]])
    return vector_result("r37_fuzzy_complement","one minus each membership",v,choices)
