# SPDX-License-Identifier: Apache-2.0
"""Feasibility under criterion-specific minimum or maximum aspiration levels."""
import re
from fractions import Fraction
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,NUM,NAME,winner
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(rf"aspiration levels=\(([^()]+)\); (how many alternatives meet every aspiration|which feasible alternative is best on ({NAME}))",t)
    if not m:return None
    ts=tuple(s.strip() for s in m[1].split(","))
    if len(ts)!=len(cs) or not all(re.fullmatch(NUM,x) for x in ts):return None
    cuts=tuple(map(Fraction,ts));ss={a:v for a,v in ds.items() if all(k*x>=k*c for k,x,c in zip(dirs,v,cuts))}
    tr="filter alternatives by every direction-aware inclusive aspiration threshold"
    if m[2].startswith("how"):return result("r36_criteria_aspiration_count",tr,len(ss),choices)
    if m[3] in cs:
        i=cs.index(m[3]);return winner(choices,{a:v[i]*dirs[i] for a,v in ss.items()},"r36_criteria_aspiration_optimum",tr)
