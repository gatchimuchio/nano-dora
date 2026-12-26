# SPDX-License-Identifier: Apache-2.0
"""Count newly inferred facts."""
from mmlu_r37n_datalog_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    fs,rs,sig,dom,t=r
    m=re.fullmatch(r"how many new facts are derived",t)
    if not m:return None
    s,rounds=closure(fs,rs)
    return result("r37_datalog_new_count","least fixed point minus initial facts",len(s)-len(fs),choices)
