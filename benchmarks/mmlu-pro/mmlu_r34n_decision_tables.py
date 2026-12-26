# SPDX-License-Identifier: Apache-2.0
"""Explicit finite payoff tables; action and state identity."""
import re
from mmlu_model_support import clean,number
from mmlu_r34n_dag import N
def parse(q):
    row=rf"{N}\s*=\s*\[[^\[\]]+\]"
    m=re.fullmatch(rf"decision table\s*:\s*states\s*=\s*\[([^\[\]]+)\][;,]\s*payoffs\s*:\s*({row}(?:\s*;\s*{row})*)(?:[.;]\s*probabilities\s*=\s*\[([^\[\]]+)\])?[.;]\s*(.+)",clean(q))
    if not m:return None
    states=tuple(x.strip() for x in m[1].split(","))
    if not 1<=len(states)<=20 or len(states)!=len(set(states)) or not all(re.fullmatch(N,x) for x in states):return None
    rows={}
    for r in re.split(r"\s*;\s*",m[2]):
        x=re.fullmatch(rf"({N})\s*=\s*\[([^\[\]]+)\]",r)
        if not x or x[1] in rows:return None
        vs=tuple(number(v.strip()) for v in x[2].split(","))
        if len(vs)!=len(states):return None
        rows[x[1]]=vs
    if not 2<=len(rows)<=30:return None
    ps=None
    if m[3]:
        ps=tuple(number(v.strip()) for v in m[3].split(","))
        if len(ps)!=len(states) or any(p<0 or p>1 for p in ps) or sum(ps)!=1:return None
    return states,rows,ps,m[4]
def bind_action(choices,rows,vs,mode,rule,trace):
    if set(rows)!=set(vs):return None
    k=(max if mode=="max" else min)(vs.values());winners=[n for n,v in vs.items() if v==k]
    if len(winners)!=1:return None
    hits=[i for i,c in enumerate(choices) if clean(c)==winners[0]]
    if len(hits)==1:return hits[0],rule,f"{trace}; action scores {sorted(vs.items())}",winners[0]
    return None
