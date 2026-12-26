# SPDX-License-Identifier: Apache-2.0
"""Combined normalized plausibility."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read_two(q)
    if not r:return None
    f,a,b,t=r
    m=re.fullmatch(r"what is the combined plausibility of (\{[^{}]*\})",t)
    if not m:return None
    s=names(m[1])
    if not s<=f:return None
    return result("r37_evidence_combined_plausibility","normalized Dempster mass then upper plausibility",pl(norm_comb(combination(a,b)),s),choices,"rate")
