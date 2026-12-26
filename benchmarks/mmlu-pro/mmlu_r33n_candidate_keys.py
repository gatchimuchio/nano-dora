# SPDX-License-Identifier: Apache-2.0
"""Minimal superkeys and prime attributes from full closure enumeration."""
import re
from mmlu_model_support import clean,result
from mmlu_r33n_fd_support import read,attrs,keys,close
def infer(q,choices):
    data=read(q)
    if not data:return None
    u,fs,t=data
    ks=keys(u,fs)
    if t in ("how many candidate keys are there","what is the number of candidate keys"):
        return result("r33_candidate_key_count",repr(tuple(tuple(sorted(k)) for k in ks)),len(ks),choices)
    m=re.fullmatch(r"which(?: of the following)?(?: (?:attribute set|set of attributes|set))? is (a candidate key|a superkey|not a superkey|not a candidate key)",t)
    if m:
        vals=[attrs(clean(c)) for c in choices]
        if None in vals or any(not x<=u for x in vals):return None
        hits=[]
        for i,v in enumerate(vals):
            ok=v in ks if m[1].endswith("candidate key") else close(v,fs)==u
            if m[1].startswith("not "):ok=not ok
            if ok:hits.append(i)
        if len(hits)==1:return hits[0],"r33_candidate_key_property",f"minimal keys {tuple(tuple(sorted(k)) for k in ks)}",clean(choices[hits[0]])
    m=re.fullmatch(r"(?:what|which) (?:are|is) (?:the )?(prime attributes|nonprime attributes|non-prime attributes)",t)
    if m:
        prime=frozenset().union(*ks);wanted=prime if m[1]=="prime attributes" else u-prime
        hits=[i for i,c in enumerate(choices) if attrs(clean(c))==wanted]
        if len(hits)==1:return hits[0],"r33_prime_attributes",f"all candidate keys {ks}",repr(sorted(wanted))
    return None
