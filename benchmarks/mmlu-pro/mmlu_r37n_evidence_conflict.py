# SPDX-License-Identifier: Apache-2.0
"""Conflict mass of two independent sources."""
from mmlu_r37n_evidence_support import *
@guarded
def infer(q,choices):
    r=read_two(q)
    if not r:return None
    f,a,b,t=r
    m=re.fullmatch(r"what is the conflict mass",t)
    if not m:return None
    return result("r37_evidence_conflict","intersect source focal sets and sum empty intersections",combination(a,b).get(frozenset(),0),choices,"rate")
