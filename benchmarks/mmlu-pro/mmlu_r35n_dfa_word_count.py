# SPDX-License-Identifier: Apache-2.0
"""Count distinct accepted words of specified length, retaining symbol multiplicity."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_dfa_language import one
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=one(q)
    if not r:return None
    (ns,sy,start,acc,d),t=r
    m=re.fullmatch(r"how many distinct words of length (\d{1,3}) are accepted",t)
    if not m or int(m[1])>100:return None
    cur={x:int(x==start) for x in ns}
    for _ in range(int(m[1])):
        nxt=dict.fromkeys(ns,0)
        for x in ns:
            for s in sy:nxt[d[x,s]]+=cur[x]
        cur=nxt
    return result("r35_dfa_word_count","advance word counts by alphabet symbol, then sum accepting state counts",sum(cur[x] for x in acc),choices)
