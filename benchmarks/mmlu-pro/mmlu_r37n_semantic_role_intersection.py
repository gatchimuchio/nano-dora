# SPDX-License-Identifier: Apache-2.0
"""Retrieve the exact common value of one typed relationship across multiple subjects."""
import re
from mmlu_model_support import clean
from mmlu_r34n_constraints import guarded
from mmlu_r37n_kb import kb,R,ROLES,term
@guarded
def infer(q,choices):
    m=re.fullmatch(rf"what (?:is|are) (?:a|the) shared ({R}) of (.+?)",clean(q))
    if not m:return None
    g=kb();r=ROLES[m[1]]
    ns=tuple(g.known(x) for x in re.split(r"\s*;\s*|\s+and\s+",m[2]))
    if not 2<=len(ns)<=5 or None in ns or len(set(ns))!=len(ns):return None
    vals=[set(g.step(n,r)) for n in ns]
    if any(not v for v in vals):return None
    common=set.intersection(*vals);i=g.select_values(choices,common,r)
    if i is not None:return i,"r37_semantic_role_intersection",repr((ns,r,common)),term(choices[i])
