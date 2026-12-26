# SPDX-License-Identifier: Apache-2.0
"""Infinitude of CNF language by cycles in productive reachable dependency graph."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read,productive,reachable
from mmlu_r35n_logic_support import bind_bool
@guarded
def infer(q,choices):
    r=read(q,True)
    if not r:return None
    s,ns,rs,t=r
    if t.lower()!="is the language infinite":return None
    p=productive(ns,rs);pr={x for x in rs if x[0] in p and all(z not in ns or z in p for z in x[1])}
    a=reachable(s,ns,pr)&p;adj={k:{z for u,x in pr if u==k for z in x if z in a} for k in a}
    active=set();seen=set()
    def visit(k):
        if k in active:return True
        if k in seen:return False
        active.add(k);cycle=any(visit(z) for z in adj[k])
        active.remove(k);seen.add(k);return cycle
    v=visit(s) if s in a else False
    return bind_bool(choices,v,"r36_grammar_infinite","each useful CNF binary expansion along a cycle adds a productive nonempty sibling, yielding unbounded length")
