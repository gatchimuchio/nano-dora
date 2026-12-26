# SPDX-License-Identifier: Apache-2.0
"""Bounded labeled propositional premise sets with exhaustive truth extensions."""
import re
from mmlu_model_support import clean,result
from mmlu_r31n_logic_ast import parse,variables,truth,worlds
from mmlu_r35n_logic_support import NAME,names,bind_bool,bind_text
def labeled(raw):
    d={}
    for part in raw.split(";"):
        m=re.fullmatch(rf"\s*({NAME})\s*:\s*(.+)",part)
        if not m or m[1] in d:raise ValueError("premise identity")
        t=parse(m[2])
        if t is None:raise ValueError("formula")
        d[m[1]]=t
    if not 1<=len(d)<=12:raise ValueError("premise count")
    return d
def read(q):
    m=re.fullmatch(r"labeled knowledge base: (.+)\. (.+)",clean(q))
    if not m:return None
    return labeled(m[1]),m[2]
def target(raw,ps):
    t=parse(raw)
    if t is None or not variables(t)<=set().union(*(variables(x) for x in ps.values())):raise ValueError("unknown target")
    return t
def extensions(ps):
    ws=worlds(tuple(ps.values()))
    ns=tuple(ps);masks=tuple(sum((1<<i) for i,k in enumerate(ns) if truth(ps[k],w)) for w in ws)
    return ns,ws,masks,(1<<len(ns))-1
def subset(raw,ns):
    s=names(clean(raw))
    if not s<=set(ns):raise ValueError("unknown premise label")
    return sum(1<<i for i,n in enumerate(ns) if n in s)
def scope(mask,ns):return tuple(n for i,n in enumerate(ns) if mask&(1<<i))
def sets_answer(choices,valid,ns,rule,trace):
    hits=[]
    for i,c in enumerate(choices):
        try:x=subset(c,ns)
        except ValueError:continue
        if x in valid:hits.append(i)
    if len(hits)==1:return hits[0],rule,trace,repr(scope(subset(choices[hits[0]],ns),ns))
def maximal_masks(ms):
    uniq=set(ms)
    return {x for x in uniq if not any(x!=y and x&y==x for y in uniq)}
