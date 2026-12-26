# SPDX-License-Identifier: Apache-2.0
"""Satisfiability and relation entailment in a bounded qualitative interval network."""
import re,itertools
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import names,NAME,bind_bool,bind_text
from mmlu_r36n_interval_support import relation,REL
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(r"allen network: intervals=(\{[^{}]+\}); constraints: (.+)\. (.+)",clean(q))
    if not m:return None
    ns=names(m[1]);cs=[]
    if not 2<=len(ns)<=4:return None
    for raw in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME}) (.+?) ({NAME})\s*",raw)
        if not a or a[1]==a[3] or not {a[1],a[3]}<=ns or a[2] not in REL:return None
        cs.append(a.groups())
    if not 1<=len(cs)<=12 or len(cs)!=len(set(cs)):return None
    t=m[3];q2=re.fullmatch(rf"(?:which relation must hold from|which relation is possible from) ({NAME}) to ({NAME})",t)
    if t!="is the network consistent" and (not q2 or not set(q2.groups())<=ns):return None
    points=tuple(itertools.combinations(range(2*len(ns)),2))
    order=sorted(ns,key=lambda x:(-sum(x in (u,v) for u,_,v in cs),x))
    def solutions(w,k):
        if k==len(order):yield dict(w);return
        a=order[k]
        for span in points:
            w[a]=span
            if all(u not in w or v not in w or relation(w[u],w[v])==rel for u,rel,v in cs):yield from solutions(w,k+1)
        w.pop(a,None)
    allw=solutions({},0);tr="exhaust finite endpoint order/equality patterns satisfying every declared Allen constraint"
    if t=="is the network consistent":return bind_bool(choices,next(allw,None) is not None,"r36_interval_network_consistent",tr)
    vs={relation(w[q2[1]],w[q2[2]]) for w in allw}
    if not vs or ("must hold" in t and len(vs)!=1):return None
    return bind_text(choices,vs,"r36_interval_network_relation",tr)
