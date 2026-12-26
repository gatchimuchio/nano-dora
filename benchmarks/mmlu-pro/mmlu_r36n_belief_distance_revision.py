# SPDX-License-Identifier: Apache-2.0
"""Minimum-Hamming-distance belief revision over an explicitly finite atom set."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r31n_logic_ast import parse,truth,variables,worlds
from mmlu_r35n_logic_support import names,bind_bool
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"belief revision: atoms=(\{[^{}]+\}); prior: (.+?); new information: (.+?)\. (.+)",clean(q))
    if not m:return None
    ns=names(m[1]);prior,new=parse(m[2]),parse(m[3])
    if ns&{"true","false","not","and","or","xor","implies","iff"} or any(not re.fullmatch(r"[a-z][a-z0-9_]{0,12}",x) for x in ns):return None
    if not prior or not new or not (variables(prior)|variables(new))<=ns or len(ns)>10:return None
    ws=worlds((prior,new),extra=ns);olds=[w for w in ws if truth(prior,w)];news=[w for w in ws if truth(new,w)]
    if not olds or not news:return None
    dist=lambda a,b:sum(a[n]!=b[n] for n in ns)
    ds=[min(dist(a,b) for a in olds) for b in news];lo=min(ds);chosen=[w for w,d in zip(news,ds) if d==lo]
    tr="minimize Hamming distance to any prior satisfying valuation among models of new information"
    if m[4]=="what is the minimum revision distance":return result("r36_belief_revision_distance",tr,lo,choices)
    if m[4]=="how many revised valuations remain":return result("r36_belief_revision_count",tr,len(chosen),choices)
    a=re.fullmatch(r"is (.+) entailed after revision",m[4])
    if a:
        f=parse(a[1])
        if f and variables(f)<=ns:return bind_bool(choices,all(truth(f,w) for w in chosen),"r36_belief_revision_entailment",tr)
