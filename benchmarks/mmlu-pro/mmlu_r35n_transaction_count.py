# SPDX-License-Identifier: Apache-2.0
"""Count exact conflict-equivalent serial orders using subset dynamic programming."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_transaction_schedules import schedule
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(?:database |transaction )?schedule\s*:\s*(.+)\. how many conflict-equivalent serial orders are there",clean(q))
    if not m:return None
    tx,edges,*_=schedule(m[1]);ns=sorted(tx);bits={a:1<<i for i,a in enumerate(ns)}
    req={a:sum(bits[b] for b,c in edges if c==a) for a in ns}
    full=(1<<len(ns))-1;dp=[0]*(full+1);dp[0]=1
    for s in range(full+1):
        if not dp[s]:continue
        for a in ns:
            if not s&bits[a] and not req[a]&~s:dp[s|bits[a]]+=dp[s]
    return result("r35_transaction_serial_count","count all topological linear extensions of complete precedence graph; cyclic graph yields zero",dp[-1],choices)
