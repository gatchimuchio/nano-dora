# SPDX-License-Identifier: Apache-2.0
"""Count distinct satisfying variable assignments."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"how many assignments satisfy (.+)",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    b=tuple(check(a,sig,dom) for a in body(m[1]))
    return result("r37_datalog_join_count","distinct variable assignments to full conjunction",len(solutions(b,s)),choices)
