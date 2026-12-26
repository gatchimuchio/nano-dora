# SPDX-License-Identifier: Apache-2.0
"""Check pairwise LL(1) SELECT-set disjointness."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read
from mmlu_r30q_grammar_algorithms import closure
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    s,ns,rs,t=r
    if t.lower() not in ("is this grammar ll(1)","how many overlapping pairs of select sets share a left-hand side"):return None
    nu,first,follow=closure(rs,ns,s);sets={k:[] for k in ns}
    for a,x in rs:
        v=set()
        for z in x:
            if z not in ns:v.add(z);break
            v.update(first[z])
            if z not in nu:break
        else:v.update(follow[a])
        sets[a].append(v)
    n=sum(bool(a&b) for vs in sets.values() for i,a in enumerate(vs) for b in vs[i+1:])
    tr="compute nullable FIRST/FOLLOW then check pairwise production SELECT sets with same nonterminal"
    if t.lower().startswith("is"):return bind_bool(choices,n==0,"r36_grammar_ll1_select",tr)
    return result("r36_grammar_ll1_conflicts",tr,n,choices)
