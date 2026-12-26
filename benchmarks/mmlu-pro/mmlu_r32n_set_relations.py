# SPDX-License-Identifier: Apache-2.0
"""Decide claims on complete finite-set observations."""
import re
from mmlu_model_support import clean
from mmlu_r32n_set_language import records,eval_expr,E
def claim(s,sets):
    m=re.fullmatch(r"(.+?) (is a proper subset of|is a subset of|is a superset of|is disjoint from|equals|is equal to|is not equal to) (.+)",s)
    if m:
        a,b=eval_expr(m[1],sets),eval_expr(m[3],sets)
        if a is None or b is None:return None
        return {"is a proper subset of":a<b,"is a subset of":a<=b,"is a superset of":a>=b,"is disjoint from":not a&b,"equals":a==b,"is equal to":a==b,"is not equal to":a!=b}[m[2]]
    m=re.fullmatch(rf"({E}) is (not )?(?:an element|a member) of (.+)",s)
    if m:
        v=eval_expr(m[3],sets)
        if v is not None:return (m[1] in v)!=bool(m[2])
    return None
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:given|sets|let)\s*:?\s*(.+)[.;]\s*which(?: of the following)?(?: (?:statement|claim|relation))? is (true|false|correct|incorrect)",q)
    if not m:return None
    sets=records(m[1])
    if not sets:return None
    rows=[claim(clean(c),sets) for c in choices]
    if None in rows:return None
    want=m[2] in ("true","correct");hits=[i for i,v in enumerate(rows) if v==want]
    if len(hits)==1:return hits[0],"r32_explicit_set_relation",repr(rows),str(want).lower()
    return None
