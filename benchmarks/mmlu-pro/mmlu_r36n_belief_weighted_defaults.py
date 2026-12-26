# SPDX-License-Identifier: Apache-2.0
"""Weighted soft formula maximization under inviolable hard premises."""
import re
from fractions import Fraction
from mmlu_r34n_constraints import guarded
from mmlu_r31n_logic_ast import parse,truth,worlds,formulas,variables
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"weighted belief base: hard: (.+?)\. soft: (.+?)\. (.+)",clean(q))
    if not m:return None
    hard=formulas(m[1]);soft=[]
    if not hard:return None
    for item in m[2].split(";"):
        a=re.fullmatch(r"\s*(\d{1,8}(?:/\d{1,8})?)\s*:\s*(.+)",item)
        if not a:return None
        w=Fraction(a[1]);f=parse(a[2])
        if w<=0 or f is None or any(f==x for _,x in soft):return None
        soft.append((w,f))
    if not 1<=len(soft)<=16:return None
    ws=worlds((*hard,*(f for w,f in soft)));ms=[x for x in ws if all(truth(f,x) for f in hard)]
    if not ms:return None
    scores=[sum(w for w,f in soft if truth(f,x)) for x in ms];best=max(scores);chosen=[x for x,s in zip(ms,scores) if s==best]
    tr="maximize sum of explicit positive soft weights among models satisfying every hard premise"
    if m[3]=="what is the maximum soft weight":return result("r36_weighted_defaults_score",tr,best,choices)
    if m[3]=="how many optimal valuations exist":return result("r36_weighted_defaults_count",tr,len(chosen),choices)
    a=re.fullmatch(r"is (.+) true in all optimal valuations",m[3])
    if a:
        f=parse(a[1])
        if f is not None and variables(f)<=set(ms[0]):return bind_bool(choices,all(truth(f,x) for x in chosen),"r36_weighted_defaults_entailment",tr)
