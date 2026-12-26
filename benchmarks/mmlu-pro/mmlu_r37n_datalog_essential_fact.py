# SPDX-License-Identifier: Apache-2.0
"""Base-fact necessity for entailing a target."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"is base fact (.+?) necessary to entail (.+)",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    a=check(atom(m[1],True),sig,dom);b=check(atom(m[2],True),sig,dom)
    if a not in fs or b not in s:return None
    smaller=tuple(f for f in fs if f!=a)
    v=b not in closure(smaller,rs)[0]
    return bind_bool(choices,v,"r37_datalog_essential_fact","recompute closure without exactly one base fact")
