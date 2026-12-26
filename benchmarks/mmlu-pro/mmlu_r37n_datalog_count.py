# SPDX-License-Identifier: Apache-2.0
"""Count inferred ground predicate tuples."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"how many tuples satisfy predicate ([a-z][a-z0-9_]*)",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    if m[1] not in sig:return None
    return result("r37_datalog_count","least fixed-point ground tuples",sum(p==m[1] for p,_ in s),choices)
