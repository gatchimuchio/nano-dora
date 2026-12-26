# SPDX-License-Identifier: Apache-2.0
"""Schulze winning-votes strongest-path method."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import read
from mmlu_r35n_logic_support import bind_text
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,ps,t=r
    strength={(a,b):ps[a,b] if ps[a,b]>ps[b,a] else 0 for a in ns for b in ns if a!=b}
    for k in ns:
        for a in ns:
            for b in ns:
                if len({a,b,k})==3:strength[a,b]=max(strength[a,b],min(strength[a,k],strength[k,b]))
    tr="compute maximum bottleneck strength for directed winning-vote paths"
    if re.fullmatch(r"(?:who|which candidate) wins (?:under|using) (?:the )?schulze(?: method| rule)?",t):
        w=[a for a in ns if all(strength[a,b]>=strength[b,a] for b in ns if b!=a)]
        if len(w)==1:return bind_text(choices,{w[0],"candidate "+w[0]},"r35_election_schulze",tr)
    m=re.fullmatch(r"what is the schulze winning-votes path strength from ([a-z][a-z0-9_-]*) to ([a-z][a-z0-9_-]*)",t)
    if m and m.groups() in strength:return result("r35_election_schulze_strength",tr,strength[m.groups()],choices)
    return None
