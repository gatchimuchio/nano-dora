# SPDX-License-Identifier: Apache-2.0
"""Exact logical equivalence, negation, entailment, and quantifier duality."""
import re
from mmlu_model_support import clean
from mmlu_prose_conditionals import parse,atoms,truth,models
from mmlu_prose_quantifiers import clause,_sat,NEG
def infer(q,choices):
    q=clean(q)
    if len(q)>1300:return None
    m=re.fullmatch(r"(?:which(?: of the following)?(?: (?:statement|proposition|sentence|formula))? (?:is|would be) (?:logically )?(equivalent to|the negation of|the logical negation of|entailed by|a logical consequence of|inconsistent with)|(?:what|which) is (?:the )?(negation of|contradictory of))[: ]+(.+)",q)
    if not m:return None
    mode=m[1] or m[2];target=m[3].strip(" '\"")
    neg="negation" in mode or "contradictory" in mode
    entails=mode in ("entailed by","a logical consequence of")
    discord=mode=="inconsistent with"
    try:
        a=clause(target);alts=[clause(clean(c)) for c in choices]
        hits=[]
        if a and all(alts):
            ka,x,y=a;na=(NEG[ka],x,y)
            if not _sat((a,)) or not _sat((na,)):return None
            for i,b in enumerate(alts):
                k,u,v=b;nb=(NEG[k],u,v)
                if neg:good=not _sat((a,b)) and not _sat((na,nb))
                elif entails:good=not _sat((a,nb))
                elif discord:good=not _sat((a,b))
                else:good=not _sat((a,nb)) and not _sat((na,b))
                if good:hits.append(i)
            label="finite unary predicate model"
        elif a or any(alts):return None
        else:
            a=parse(target);alts=[parse(c) for c in choices]
            ns=set().union(*(atoms(x) for x in (a,*alts)))
            ws=models((),ns);av=[truth(a,w) for w in ws]
            if not av or all(av) or not any(av):return None
            for i,b in enumerate(alts):
                bv=[truth(b,w) for w in ws]
                if neg:good=all(x!=y for x,y in zip(av,bv))
                elif entails:good=all(not x or y for x,y in zip(av,bv))
                elif discord:good=not any(x and y for x,y in zip(av,bv))
                else:good=av==bv
                if good:hits.append(i)
            label=f"all {len(ws)} complete assignments"
        if len(hits)==1:
            i=hits[0];return i,"r30_logical_formula_relation",f"{label}; {mode} against {a}",repr(alts[i])
    except (ValueError,KeyError,TypeError,OverflowError):return None
    return None
