# SPDX-License-Identifier: Apache-2.0
"""Exact individual maximin share by bounded partition enumeration."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_allocation_support import read,value,NAME
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    gs,v,al,t=r
    m=re.fullmatch(rf"(what is the maximin share of|does the allocation give at least the maximin share to) ({NAME})",t)
    if not m or m[2] not in v or len(v)**len(gs)>250000:return None
    a=m[2];weights=sorted(v[a].values(),reverse=True);bins=[0]*len(v);best=0
    def visit(i):
        nonlocal best
        if i==len(weights):best=max(best,min(bins));return
        seen=set()
        for j in range(len(bins)):
            if bins[j] in seen:continue
            seen.add(bins[j]);bins[j]+=weights[i];visit(i+1);bins[j]-=weights[i]
    visit(0)
    tr="maximize the minimum bundle value over all partitions of goods into agent-count bundles"
    if m[1].startswith("what"):return result("r36_allocation_maximin_share",tr,best,choices)
    return bind_bool(choices,value(v,a,al[a])>=best,"r36_allocation_maximin_share_met",tr)
