# SPDX-License-Identifier: Apache-2.0
"""Synchronous earliest derivation round."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"in which round is (.+) first derived",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    a=check(atom(m[1],True),sig,dom)
    if a not in rounds:return None
    return result("r37_datalog_round","first synchronous fixed-point iteration starting base at zero",rounds[a],choices)
