# SPDX-License-Identifier: Apache-2.0
"""Orthogonal factorial prediction from complete cells."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the fitted mean at \(([+,\- ,]+)\)",t)
    if not m:return None
    k=tuple(x.strip() for x in m[1].split(","))
    if k not in c:return None
    v=c[k]
    return result("r37_factorial_model_prediction","Orthogonal factorial prediction from complete cells",v,choices)
