# SPDX-License-Identifier: Apache-2.0
"""Normalized Dempster mass."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read_two(q)
    if not r:return None
    f,a,b,t=r
    m=re.fullmatch(r"what is the combined normalized mass of (\{[^{}]*\})",t)
    if not m:return None
    s=names(m[1])
    if not s or not s<=f:return None
    return result("r37_evidence_combined_mass","Dempster normalization excluding conflict",norm_comb(combination(a,b)).get(s,0),choices,"rate")
