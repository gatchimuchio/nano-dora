# SPDX-License-Identifier: Apache-2.0
"""Explicit functional role within a demonstrated parent/location scope."""
import re
from mmlu_model_support import clean
from mmlu_r33n_kb import kb,term
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:what|which(?: of the following)?) (?:is|are|best describes) (?:the )?(?:main |primary )?(?:function|role|purpose) of (.+?) (?:in|within|as part of) (.+)",q)
    if not m:return None
    g=kb();n=g.known(m[1]);scope=g.resolve(m[2])
    if not n or not scope:return None
    if not (g.path(n,scope) or g.role_holds(n,"location",scope) or g.role_holds(n,"part of",scope) or g.role_holds(scope,"component",n)):return None
    vs=g.values(n,"function");i=g.role_select(choices,vs,"function")
    if i is not None:return i,"r33_scope_bound_function",f"{n} within explicitly related {scope}; function {vs}",term(choices[i])
    return None
