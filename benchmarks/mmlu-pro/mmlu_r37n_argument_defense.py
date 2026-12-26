# SPDX-License-Identifier: Apache-2.0
"""Check defense of an argument by a set."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"does (\{{[^{{}}]*\}}) defend argument ({NAME})",t)
    if not m:return None
    ex=extensions(ns,es)
    s=names(m[1])
    if not s<=ns or m[2] not in ns:return None
    v={a for a,b in es if b==m[2]}<={b for a,b in es if a in s}
    return bind_bool(choices,v,"r37_argument_defense",f"all attackers of {m[2]} attacked by {sorted(s)}")
