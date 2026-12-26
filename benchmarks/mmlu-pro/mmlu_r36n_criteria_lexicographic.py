# SPDX-License-Identifier: Apache-2.0
"""Lexicographic preference according to explicit complete priority order."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,oriented,winner
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(r"priority order=\(([^()]+)\); which alternative is lexicographically best",t)
    if not m:return None
    order=tuple(x.strip() for x in m[1].split(","))
    if len(order)!=len(cs) or set(order)!=set(cs):return None
    z=oriented(dirs,ds);sc={k:tuple(v[cs.index(x)] for x in order) for k,v in z.items()}
    return winner(choices,sc,"r36_criteria_lexicographic","compare oriented measurements in explicitly declared priority order")
