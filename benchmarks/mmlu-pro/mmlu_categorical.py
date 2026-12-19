# SPDX-License-Identifier: Apache-2.0
"""Finite-model validation of categorical statements with explicit class terms.

Modern first-order semantics: "all"/"no" do not imply existence. Each
nonempty membership region can be represented by one object; therefore
enumerating region occupancy is complete for unary categorical claims.
"""
from itertools import product
import re

_TERM=r"[a-z][a-z-]{0,39}(?: [a-z][a-z-]{0,39}){0,2}"
_CLAUSE=re.compile(rf"(all|no|some) ({_TERM}) are (not )?({_TERM})")
_RESERVED={"all","no","some","not","and","or","if","then","only","are","is","except","unless","every","any"}

def _clean(s):
    return " ".join(s.lower().split()).rstrip(" .?!")

def _parse(text):
    m=_CLAUSE.fullmatch(_clean(text))
    if not m:return None
    quant,sub,neg,pred=m.groups()
    if sub==pred or set((sub+" "+pred).split())&_RESERVED:
        return None
    if quant=="no" and neg:return None
    mode={"all":"a","no":"e","some":"o" if neg else "i"}[quant]
    if quant=="all" and neg:mode="e"
    return mode,sub,pred

def _holds(clause,regions,names):
    op,a,b=clause
    i,j=names.index(a),names.index(b)
    included=[r for r in regions if r&(1<<i)]
    pos=any(r&(1<<j) for r in included)
    neg=any(not r&(1<<j) for r in included)
    return {"a":not neg,"e":not pos,"i":pos,"o":neg}[op]

def _models(premises,conclusions):
    terms=sorted({x for _,a,b in premises+conclusions for x in (a,b)})
    if not 2<=len(terms)<=3:return None
    size=1<<len(terms)
    models=[]
    for mask in range(1,1<<size):
        active=tuple(r for r in range(size) if mask&(1<<r))
        if all(_holds(p,active,terms) for p in premises):models.append(active)
    return terms,models

def infer(question,choices):
    if not isinstance(question,str) or len(question)>2048 or not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>256 for c in choices):
        return None
    q=_clean(question)
    q=re.sub(r"\s*;\s*","; ",q)
    m=re.fullmatch(r"(?:assume (?:that )?|premises: )(.+?)\. "
                   r"which of the following (?:statements|conclusions) (?:logically follows|necessarily follows|follows logically|is logically entailed)",q)
    v=re.fullmatch(r"(?:determine|decide) whether the following (?:categorical )?argument is valid: "
                   r"(.+?); (?:therefore|hence),? (.+)",q)
    if m:
        premises=tuple(_parse(p) for p in re.split(r"; |\. ",m[1]))
        conclusions=tuple(_parse(c) for c in choices)
        if not 1<=len(premises)<=3 or any(p is None for p in premises+conclusions):return None
        result=_models(premises,conclusions)
        if result is None:return None
        terms,models=result
        if not models:return None
        idx=[i for i,p in enumerate(conclusions) if all(_holds(p,r,terms) for r in models)]
        if len(idx)==1:
            p=conclusions[idx[0]]
            return idx[0],"categorical_entailment",f"terms={terms}; premises={premises}; occupied-region models={len(models)}; conclusion={p}",str(p)
    if v:
        premises=tuple(_parse(p) for p in re.split(r"; |\. ",v[1]))
        conclusion=_parse(v[2])
        if not 1<=len(premises)<=3 or any(p is None for p in premises) or conclusion is None:return None
        result=_models(premises,(conclusion,))
        if result is None:return None
        terms,models=result
        if not models:return None
        valid=all(_holds(conclusion,r,terms) for r in models)
        labels=tuple(_clean(c) for c in choices)
        if any(x not in ("valid","invalid") for x in labels):return None
        value="valid" if valid else "invalid"
        if labels.count(value)==1:
            return labels.index(value),"categorical_validity",f"terms={terms}; premises={premises}; models={len(models)}; counterexamples={sum(not _holds(conclusion,r,terms) for r in models)}",value
