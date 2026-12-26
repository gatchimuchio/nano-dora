# SPDX-License-Identifier: Apache-2.0
"""Ground entailment in least fixed point."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"is (.+) entailed",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    a=check(atom(m[1],True),sig,dom)
    return bind_bool(choices,a in s,"r37_datalog_entailment","least fixed point of explicit positive rules")
