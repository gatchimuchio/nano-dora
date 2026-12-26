# SPDX-License-Identifier: Apache-2.0
"""Necessary and possible claims in systems of real difference bounds."""
import re
from mmlu_model_support import clean
from mmlu_r33n_difference_constraints import premises,parse,closure,entails
def infer(q,choices):
    q=clean(q);m=re.fullmatch(r"(?:real difference constraints|difference constraints|real-valued constraints|constraints)\s*:\s*(.+)[.;]\s*which(?: of the following)?(?: (?:statement|constraint|inequality))? (must be true|necessarily follows|could be true|is possible|cannot be true|must be false)",q)
    if not m:return None
    rows=premises(m[1])
    if not rows:return None
    ns={x for a,b,_,_ in rows for x in (a,b)};ds=closure(rows)
    if ds is None:return None
    hits=[]
    for i,c in enumerate(choices):
        cand=parse(c)
        if not cand or not {x for a,b,_,_ in cand for x in (a,b)}<=ns:return None
        if m[2] in ("must be true","necessarily follows"):ok=all(entails(ds,r) for r in cand)
        else:
            possible=closure((*rows,*cand),ns) is not None
            ok=possible if m[2] in ("could be true","is possible") else not possible
        if ok:hits.append(i)
    if len(hits)==1:return hits[0],"r33_difference_entailment",f"exact closure; {m[2]}; {len(ns)} variables",clean(choices[hits[0]])
    return None
