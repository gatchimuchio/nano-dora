# SPDX-License-Identifier: Apache-2.0
"""Directed ancestors, descendants and causal path counts in a finite DAG."""
import re
from mmlu_r34n_dag import read,reach,N,names
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"(?:what are|find|count) (?:the )?(?:strict )?(ancestors|descendants) of ({N})",t)
    if m and m[2] in ns:
        vs=reach(ns,es,{m[2]},m[1]=="ancestors")-{m[2]}
        if t.startswith("count"):return result("r34_dag_reach_count",f"{m[1]} of {m[2]}: {sorted(vs)}",len(vs),choices)
        hits=[i for i,c in enumerate(choices) if names(clean(c))==vs]
        if len(hits)==1:return hits[0],"r34_dag_reach_set",f"{m[1]} of {m[2]}",repr(sorted(vs))
    m=re.fullmatch(rf"how many directed paths are there from ({N}) to ({N})",t)
    if m and m[1]!=m[2] and set(m.groups())<=ns:
        from functools import lru_cache
        @lru_cache(maxsize=None)
        def paths(a):
            return 1 if a==m[2] else sum(paths(b) for x,b in es if x==a)
        return result("r34_dag_path_count",f"directed path recurrence from {m[1]} to {m[2]}",paths(m[1]),choices)
    return None
