# SPDX-License-Identifier: Apache-2.0
"""Identify formal argument patterns by structural subject-preserving unification."""
import re
from mmlu_model_support import clean
from mmlu_r31n_logic_ast import parse as symbolic
from mmlu_r32n_logic_language import parse as prose
LABELS={"modus ponens":"mp","affirming the antecedent":"mp","modus tollens":"mt","denying the consequent":"mt","affirming the consequent":"ac","denying the antecedent":"da","hypothetical syllogism":"hs","disjunctive syllogism":"ds"}
def classify(p,q,t):
    result=set()
    for a,b in ((p,q),(q,p)):
        if a[0]=="imp":
            x,y=a[1:]
            if b==x and t==y:result.add("mp")
            if b==("not",y) and t==("not",x):result.add("mt")
            if b==y and t==x:result.add("ac")
            if b==("not",x) and t==("not",y):result.add("da")
            if b[0]=="imp" and y==b[1] and t==("imp",x,b[2]):result.add("hs")
        if a[0]=="or":
            x,y=a[1:]
            if (b==("not",x) and t==y) or (b==("not",y) and t==x):result.add("ds")
    return result
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"premises\s*:\s*(.+?);\s*(.+?)[.]\s*conclusion\s*:\s*(.+?)[.]\s*(?:which(?: of the following)?|what) (?:argument form|rule of inference|fallacy|logical form) (?:is (?:illustrated|used|shown|represented)|does this exemplify)",q)
    if not m:return None
    cs=[LABELS.get(clean(c)) for c in choices]
    if None in cs:return None
    found=set()
    for parse in (symbolic,prose):
        ts=[parse(x) for x in m.groups()]
        if None not in ts:found.update(classify(*ts))
    if len(found)!=1:return None
    label=next(iter(found));hits=[i for i,c in enumerate(cs) if c==label]
    if len(hits)==1:return hits[0],"r32_structural_argument_form","premises and conclusion match a unique formal pattern",label
    return None
