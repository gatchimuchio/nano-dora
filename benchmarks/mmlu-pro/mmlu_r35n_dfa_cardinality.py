# SPDX-License-Identifier: Apache-2.0
"""Finite/infinite regular language and exact finite language cardinality."""
from mmlu_r34n_constraints import guarded
from mmlu_r35n_dfa_language import one,reach
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=one(q)
    if not r:return None
    (ns,sy,start,acc,d),t=r
    if t not in ("is the accepted language infinite","how many distinct words are accepted"):return None
    adj={x:{d[x,s] for s in sy} for x in ns};rev={x:{u for u in ns if x in adj[u]} for x in ns}
    useful=reach({start},adj)&reach(acc,rev)
    seen=set();active=set();memo={}
    def run(x):
        if x in active:raise ArithmeticError("productive cycle")
        if x in seen:return memo[x]
        active.add(x)
        count=int(x in acc)+sum(run(d[x,s]) for s in sy if d[x,s] in useful)
        active.remove(x);seen.add(x);memo[x]=count;return count
    try:n=run(start) if start in useful else 0
    except ArithmeticError:
        if t.startswith("is"):return bind_bool(choices,True,"r35_dfa_infinite_language","reachable productive directed cycle exists")
        return None
    tr="restrict to reachable states leading to acceptance and count accepting words along the acyclic productive graph"
    if t.startswith("is"):return bind_bool(choices,False,"r35_dfa_finite_language",tr)
    return result("r35_dfa_finite_cardinality",tr,n,choices)
