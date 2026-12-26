# SPDX-License-Identifier: Apache-2.0
"""Tautology, contradiction, contingency and satisfying-world cardinality."""
import re
from mmlu_model_support import clean,result
from mmlu_prose_conditionals import parse,atoms,truth,models
def classify(t):
    worlds=models((),atoms(t));values=[truth(t,w) for w in worlds]
    return "tautology" if all(values) else "contradiction" if not any(values) else "contingency"
def infer(q,choices):
    q=clean(q)
    if len(q)>1200:return None
    try:
        m=re.fullmatch(r"which(?: of the following)?(?: statement| proposition| formula| sentence)? is (?:a |an )?(tautology|contradiction|contingency|logically valid formula|logically impossible formula)",q)
        if m:
            want={"logically valid formula":"tautology","logically impossible formula":"contradiction"}.get(m[1],m[1])
            terms=[parse(c) for c in choices];labels=[classify(t) for t in terms]
            hits=[i for i,x in enumerate(labels) if x==want]
            if len(hits)==1:return hits[0],"r30_formula_classification",f"{want} by exhaustive truth assignments",repr(terms[hits[0]])
        m=re.fullmatch(r"(?:classify|what is the logical classification of)(?: the following (?:formula|proposition|statement))?[: ]+(.+)",q)
        if m:
            t=parse(m[1]);label=classify(t);hits=[i for i,c in enumerate(choices) if clean(c)==label]
            if len(hits)==1:return hits[0],"r30_formula_classification",repr(t),label
        m=re.fullmatch(r"how many (?:truth assignments|valuations|rows of the truth table) (?:satisfy|make true)[: ]+(.+)",q)
        if m:
            t=parse(m[1]);ns=atoms(t);ws=models((t,),ns)
            return result("r30_formula_model_count",f"enumerated 2^{len(ns)} assignments",len(ws),choices)
    except (ValueError,TypeError,KeyError,OverflowError):return None
    return None
