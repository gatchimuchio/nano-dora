# SPDX-License-Identifier: Apache-2.0
"""Explicit complete ranking profiles for pairwise election rules."""
import re
from mmlu_model_support import clean,result
from mmlu_social_choice import profile,pairwise
from mmlu_r35n_logic_support import bind_text
def read(q):
    m=re.fullmatch(r"(?:voter rankings|voting profile|ballot profile|preference profile)\s*:\s*(.+)[.;]\s*(.+)",clean(q))
    if not m:return None
    votes,ns=profile(m[1])
    if len(ns)>12:raise ValueError("candidate bound")
    return sorted(ns),{(a,b):pairwise(votes,a,b) for a in ns for b in ns if a!=b},m[2]
def choose(q,choices,method,score,rule,score_method):
    r=read(q)
    if not r:return None
    ns,ps,t=r
    sc=score(ns,ps)
    a=re.fullmatch(rf"(?:who|which candidate) wins (?:under|using) (?:the )?{method}(?: rule| method)?",t)
    tr="apply declared method to every pairwise ballot comparison"
    if a:
        w=[n for n,v in sc.items() if v==max(sc.values())]
        if len(w)==1:return bind_text(choices,{w[0],"candidate "+w[0]},rule,tr)
    a=re.fullmatch(rf"(?:what is|calculate) (?:the )?{score_method} score (?:of|for) ([a-z][a-z0-9_-]*)",t)
    if a and a[1] in sc:return result(rule+"_score",tr,sc[a[1]],choices)
    return None
