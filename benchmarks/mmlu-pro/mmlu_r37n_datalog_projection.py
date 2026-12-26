# SPDX-License-Identifier: Apache-2.0
"""Variable witnessing in a conjunctive query."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"what is the set of values of (\?[a-z][a-z0-9_]*) satisfying (.+)",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    b=tuple(check(a,sig,dom) for a in body(m[2]))
    if m[1] not in {x for _,a in b for x in a}:return None
    v=frozenset(e[m[1]] for e in solutions(b,s))
    return set_answer(choices,dom,{v},"r37_datalog_projection","conjunctive query over least fixed point")
