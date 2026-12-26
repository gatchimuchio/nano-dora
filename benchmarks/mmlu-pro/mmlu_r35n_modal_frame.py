# SPDX-License-Identifier: Apache-2.0
"""Kripke frame properties from the explicit accessibility relation."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_kripke import read
from mmlu_r35n_logic_support import bind_bool,bind_text
from mmlu_model_support import clean
import re
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,vs,t=r
    p={"reflexive":all((s,s) in es for s in ns),"symmetric":all((b,a) in es for a,b in es),
       "transitive":all((a,d) in es for a,b in es for c,d in es if b==c),
       "serial":all(any(a==s for a,b in es) for s in ns),
       "euclidean":all((b,d) in es for a,b in es for c,d in es if a==c),
       "antisymmetric":all(a==b or (b,a) not in es for a,b in es)}
    m=re.fullmatch(r"is the accessibility relation (.+)",t)
    if m and m[1] in p:return bind_bool(choices,p[m[1]],"r35_kripke_frame_property",f"frame properties {p}")
    if t=="which listed property does the accessibility relation satisfy" and all(clean(c) in p for c in choices):
        return bind_text(choices,{k for k,v in p.items() if v},"r35_kripke_frame_choice",f"frame properties {p}")
    return None
