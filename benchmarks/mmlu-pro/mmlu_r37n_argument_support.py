# SPDX-License-Identifier: Apache-2.0
"""Finite Dung argumentation, including self-attacks, exact set semantics."""
import re
from functools import lru_cache
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import names,edges,NAME,bind_bool
from mmlu_r34n_constraints import guarded

def read(q):
    m=re.fullmatch(r"(?:abstract argumentation framework|argumentation framework): arguments=(\{[^{}]*\}); attacks=(\{[^{}]*\})\. (.+)",clean(q))
    if not m:return None
    ns=names(m[1]);es=edges(m[2],ns)
    if not 1<=len(ns)<=12:raise ValueError("argument count")
    return ns,es,m[3]

@lru_cache(maxsize=32)
def extensions(ns,es):
    vs=tuple(sorted(ns));att={v: frozenset(a for a,b in es if b==v) for v in vs}
    masks=[]
    for i in range(1<<len(vs)):
        s=frozenset(x for j,x in enumerate(vs) if i&(1<<j))
        struck=frozenset(b for a,b in es if a in s)
        defended=frozenset(v for v in vs if att[v]<=struck)
        if s&struck:continue
        masks.append((s,struck,defended))
    conflict_free={s for s,_,_ in masks}
    admissible={s for s,_,d in masks if s<=d}
    complete={s for s,_,d in masks if s==d}
    stable={s for s,a,_ in masks if s|a==ns}
    preferred={s for s in admissible if not any(s<t for t in admissible)}
    grounded={s for s in complete if all(s<=t for t in complete)}
    return {"conflict-free":conflict_free,"admissible":admissible,"complete":complete,
            "stable":stable,"preferred":preferred,"grounded":grounded}

SEM="conflict-free|admissible|complete|stable|preferred|grounded"
def set_answer(choices,ns,valid,rule,trace):
    hits=[]
    for i,c in enumerate(choices):
        try:s=names(clean(c))
        except ValueError:continue
        if s<=ns and s in valid:hits.append((i,s))
    if len(hits)==1:return hits[0][0],rule,trace,repr(tuple(sorted(hits[0][1])))
