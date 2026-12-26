# SPDX-License-Identifier: Apache-2.0
"""Intersection, difference, or pairwise union measure of continuous intervals."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import read,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    d,t=r
    m=re.fullmatch(rf"what is the duration of (overlap|union|the part of the first outside the second) for ({NAME}) and ({NAME})",t)
    if not m or not {m[2],m[3]}<=set(d):return None
    a,b=d[m[2]],d[m[3]];i=max(0,min(a[1],b[1])-max(a[0],b[0]))
    v={"overlap":i,"union":a[1]-a[0]+b[1]-b[0]-i,"the part of the first outside the second":a[1]-a[0]-i}[m[1]]
    return result("r36_interval_measure","exact continuous half-open measure from endpoints and their intersection",v,choices)
