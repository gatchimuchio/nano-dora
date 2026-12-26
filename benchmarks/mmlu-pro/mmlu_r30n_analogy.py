# SPDX-License-Identifier: Apache-2.0
"""Analogical transport of explicitly witnessed directed relationships."""
import re
from mmlu_model_support import clean
from mmlu_r30n_kb import kb,term

def infer(q,choices):
    q=clean(q);g=kb()
    m=re.fullmatch(r"(?:complete the analogy[: ]+)?(.+?) is to (.+?) as (.+?) is to(?: (?:what|___|which of the following))?",q)
    if not m:m=re.fullmatch(r"(?:complete the analogy[: ]+)?([^:]+)\s*:\s*([^:]+)\s*::\s*([^:]+)\s*:\s*(?:\?|___)?",q)
    if not m:return None
    a,b,c=map(term,m.groups());a,c=g.known(a),g.known(c);b=g.resolve(b)
    if not a or not b or not c or a==c:return None
    candidates=[];w=[]
    for (n,r),vals in g.facts.items():
        if n==a and any(g.equal(b,v) for v in vals):
            out=g.values(c,r)
            if not out:return None
            candidates.append(set(out));w.append(r)
    if g.path(a,b):
        if b not in g.parents.get(a,()):return None
        out=g.parents.get(c,())
        if not out:return None
        candidates.append(set(out));w.append("direct_parent")
    if not candidates:return None
    hits=[g.select(choices,s) for s in candidates]
    if None in hits or len(set(hits))!=1:return None
    i=hits[0];return i,"r30_directed_analogy",f"{a}->{b}; shared relations {w}; {c}->{choices[i]}",term(choices[i])
