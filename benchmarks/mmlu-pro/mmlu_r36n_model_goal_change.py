# SPDX-License-Identifier: Apache-2.0
"""Retrieve a different output of the same complete model observation without changing premises."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_model_prose_support import raw,one
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(.+?)\. Instead, (?:find|calculate|what is) (?:the )?(.+)",raw(q),re.I)
    if not m:return None
    r=one(m[1]);o=[x for k,x in r.model.outputs.items() if re.fullmatch(k,clean(m[2]))]
    if len(o)!=1 or o[0] is r.output:return None
    p=o[0].bind(dict(r.fields),choices)
    if p:return p[0],"r36_model_goal_change_"+p[1],f"preserve full original fields {r.fields}; replace original goal {r.target} with {m[2]}; {p[2]}",p[3]
