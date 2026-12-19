# SPDX-License-Identifier: Apache-2.0
"""Finite countermodel semantics for categorical syllogisms.

Under Boolean semantics universals have no existential import. Enumerate
all occupancy subsets of the eight regions of three unary predicates.
The input explicitly declares the logical interpretation or asks for the
modern validity of a symbolic mood and figure.
"""
import re
from itertools import product

_FIGURES={1:(("m","p"),("s","m")),2:(("p","m"),("s","m")),
          3:(("m","p"),("m","s")),4:(("p","m"),("m","s"))}

def _evaluate(mood,left,right,regions):
    if mood=="a":return not any(left in r and right not in r for r in regions)
    if mood=="e":return not any(left in r and right in r for r in regions)
    if mood=="i":return any(left in r and right in r for r in regions)
    return any(left in r and right not in r for r in regions)

def _models(mood,figure,boolean):
    pairs=(*_FIGURES[figure],("s","p"))
    regions=[frozenset(k for k,present in zip("smp",row) if present)
             for row in product((0,1),repeat=3)]
    possible=counter=0
    for mask in range(1,256): # nonempty domain; predicates may be empty
        active=[r for i,r in enumerate(regions) if mask>>i&1]
        if not boolean and not all(any(k in r for r in active) for k in "smp"):
            continue
        if all(_evaluate(m,*pair,active) for m,pair in zip(mood[:2],pairs[:2])):
            possible+=1
            if not _evaluate(mood[2],*pairs[2],active):counter+=1
    return possible,counter

def _label(s):
    return " ".join(s.lower().split()).rstrip(".?")

def infer(question,choices):
    if len(question)>1200 or not re.search(r"syllogism|mood|figure|existential import|boolean interpretation|modern interpretation|set-theoretic interpretation",question,re.I):return
    q=_label(question);c=tuple(map(_label,choices))
    # Require explicitly stated existential convention for any validity
    # judgment. Classical Aristotelian usage is not necessarily identical
    # to the all-three-terms-nonempty interpretation.
    boolean=r"(?:under (?:the )?(?:boolean|modern|set-theoretic) interpretation|assuming no existential import)"
    query=r"(?:which (?:of the following )?(?:categorical )?syllogisms? (?:is|are) valid|which (?:of the following )?(?:moods?|mood and figure combinations?) (?:is|are) valid)"
    if re.fullmatch(boolean+r",? "+query,q) or re.fullmatch(query+r" "+boolean,q):
        facts=[]
        for i,s in enumerate(c):
            if not (m:=re.fullmatch(r"([aeio]{3})[- ]?([1-4])",s)):return
            n,k=_models(m[1],int(m[2]),True)
            if n and k==0:facts.append((i,m[1],m[2],n))
        if len(facts)==1:
            i,mood,fig,n=facts[0]
            return i,"categorical_model_check",f"mood={mood}; figure={fig}; all {n} premise models satisfy conclusion",mood+fig
    m=re.fullmatch(boolean+r",? (?:is (?:the )?(?:categorical )?syllogism |is )([aeio]{3})[- ]?([1-4]) valid",q)
    if m:
        n,k=_models(m[1],int(m[2]),True)
        if sorted(c)!=["no","yes"] and sorted(c)!=["invalid","valid"]:return
        if not n:return
        value=("yes" if not k else "no") if "yes" in c else ("valid" if not k else "invalid")
        return c.index(value),"categorical_single_validity",f"{n} premise models; {k} countermodels",value
