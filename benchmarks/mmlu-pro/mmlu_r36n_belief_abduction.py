# SPDX-License-Identifier: Apache-2.0
"""Minimum labeled hypotheses consistently entailing an observation."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import labeled,sets_answer
from mmlu_r31n_logic_ast import parse,truth,worlds,formulas,variables
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"abductive problem: background: (.+?)\. hypotheses: (.+?)\. observation: (.+?)\. (.+)",clean(q))
    if not m:return None
    bg=formulas(m[1]);hs=labeled(m[2]);f=parse(m[3])
    if not bg or f is None or not variables(f)<=set().union(*(variables(t) for t in (*bg,*hs.values()))):return None
    ns=tuple(hs);ws=worlds((*bg,*hs.values(),f));sat=set();bad=set()
    for w in ws:
        if not all(truth(t,w) for t in bg):continue
        mask=sum(1<<i for i,n in enumerate(ns) if truth(hs[n],w));sat.add(mask)
        if not truth(f,w):bad.add(mask)
    for i in range(len(ns)):
        sat|={x&~(1<<i) for x in sat};bad|={x&~(1<<i) for x in bad}
    valid=sat-bad
    if not valid:return None
    n=min(x.bit_count() for x in valid);ss={x for x in valid if x.bit_count()==n}
    tr="enumerate background-consistent worlds; smallest hypothesis set excluding every observation countermodel"
    if m[4]=="what is the minimum number of hypotheses":return result("r36_abductive_count",tr,n,choices)
    if m[4]=="which is a minimum-cardinality explanation":return sets_answer(choices,ss,ns,"r36_abductive_explanation",tr)
