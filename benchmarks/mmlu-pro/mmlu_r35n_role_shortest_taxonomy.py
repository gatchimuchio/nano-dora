# SPDX-License-Identifier: Apache-2.0
"""Shortest explicit category path; no unrecorded membership depth."""
import re
from mmlu_model_support import clean,result
from mmlu_r35n_kb import kb
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(r"what is the minimum number of taxonomy edges from (.+?) to (.+)",q)
    if not m:return None
    g=kb();a,b=g.known(m[1]),g.resolve(m[2])
    if not a or not b:return None
    if a==b:return result("r35_taxonomy_distance","identical registered node",0,choices)
    p=g.path(a,b)
    if p:return result("r35_taxonomy_distance",f"breadth-first explicit path {p}",len(p)-1,choices)
    return None
