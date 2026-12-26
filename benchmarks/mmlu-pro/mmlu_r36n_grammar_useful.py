# SPDX-License-Identifier: Apache-2.0
"""Generating/reachable/useful nonterminals and language emptiness."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_grammar_support import read,productive,reachable
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    s,ns,rs,t=r;p=productive(ns,rs);a=reachable(s,ns,rs)
    pr={x for x in rs if x[0] in p and all(z not in ns or z in p for z in x[1])}
    useful=reachable(s,ns,pr)&p
    t=t.lower();values={"generating":p,"reachable":a,"useful":useful}
    tr="productive fixed point, reachability, and reachability after deleting unproductive productions"
    if t=="is the language empty":return bind_bool(choices,s not in p,"r36_grammar_empty",tr)
    m=re.fullmatch(r"(how many|which) (generating|reachable|useful) nonterminals(?: are there)?",t)
    if m:
        v=values[m[2]]
        if m[1]=="how many":return result("r36_grammar_nonterminal_count",tr,len(v),choices)
        hits=[i for i,c in enumerate(choices) if c.strip() in v]
        if len(hits)==1:return hits[0],"r36_grammar_nonterminal_select",tr,choices[hits[0]].strip()
