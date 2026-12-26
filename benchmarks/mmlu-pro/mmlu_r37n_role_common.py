# SPDX-License-Identifier: Apache-2.0
"""Intersect multiple named subjects' explicit values for the same role."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,R,ROLES,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"(?:what|which) (?:is|are) (?:the )?(?:common|shared) ({R}) of (.+?) and (.+?)(?: and (.+?))?",q)
    if not m:return None
    g=kb();r=ROLES[m[1]];ns=tuple(g.known(x) for x in m.groups()[1:] if x)
    if not all(ns) or len(set(ns))!=len(ns):return None
    vals=[g.step(n,r) for n in ns]
    if not all(vals):return None
    vs=tuple(v for v in vals[0] if all(any(g.role_equal(r,v,o) for o in s) for s in vals[1:]))
    i=g.select_values(choices,vs,r)
    if i is not None:return i,"r37_common_role_value",f"{ns}; explicit {r} intersection {vs}",term(choices[i])
    return None
