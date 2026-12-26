# SPDX-License-Identifier: Apache-2.0
"""Enumerate rankings maximizing total pairwise agreement (bounded Kemeny-Young)."""
import itertools,re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import read
from mmlu_r35n_logic_support import bind_text
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,ps,t=r
    if len(ns)>8:return None
    if t not in ("who wins under kemeny-young","which candidate wins under kemeny-young","what is the maximum kemeny agreement score"):return None
    best=-1;w=set()
    for order in itertools.permutations(ns):
        sc=sum(ps[a,b] for i,a in enumerate(order) for b in order[i+1:])
        if sc>best:best=sc;w={order[0]}
        elif sc==best:w.add(order[0])
    tr="enumerate all complete rankings and maximize total pairwise ballot agreement"
    if t.startswith("what"):return result("r35_election_kemeny_score",tr,best,choices)
    if len(w)==1:
        a=w.pop();return bind_text(choices,{a,"candidate "+a},"r35_election_kemeny",tr)
