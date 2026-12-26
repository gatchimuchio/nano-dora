# SPDX-License-Identifier: Apache-2.0
"""Ranked pairs using descending positive margin; abstain on unspecified tied margins."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import read
from mmlu_r35n_logic_support import bind_text
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,ps,t=r
    if not re.fullmatch(r"(?:who|which candidate) wins (?:under|using) (?:the )?ranked pairs(?: by margin)?",t):return None
    es=sorted(((ps[a,b]-ps[b,a],a,b) for a in ns for b in ns if a!=b and ps[a,b]>ps[b,a]),reverse=True)
    if len({v for v,a,b in es})!=len(es):return None
    d={a:set() for a in ns}
    def reach(a,b):
        visited=set();stack=[a]
        while stack:
            n=stack.pop()
            if n==b:return True
            if n not in visited:visited.add(n);stack.extend(d[n])
        return False
    for v,a,b in es:
        if not reach(b,a):d[a].add(b)
    w=set(ns)-set().union(*d.values())
    if len(w)==1:
        a=w.pop();return bind_text(choices,{a,"candidate "+a},"r35_election_ranked_pairs","lock distinct victory margins in descending order unless they create a cycle")
