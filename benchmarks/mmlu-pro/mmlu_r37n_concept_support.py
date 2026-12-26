# SPDX-License-Identifier: Apache-2.0
"""Formal concept analysis of explicitly supplied finite relational incidence."""
import re
from itertools import combinations
from fractions import Fraction as F
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import NAME,names,bind_bool
from mmlu_r37n_argument_support import set_answer
from mmlu_r34n_constraints import guarded
from functools import lru_cache
def read(q):
    m=re.fullmatch(r"formal context: objects=(\{[^{}]*\}); attributes=(\{[^{}]*\}); incidence: (.+)\. (.+)",clean(q))
    if not m:return None
    os,ats=names(m[1]),names(m[2]);rows={}
    if not 1<=len(os)<=14 or not 1<=len(ats)<=14:raise ValueError("context size")
    for x in m[3].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=(\{{[^{{}}]*\}})\s*",x)
        if not a or a[1] not in os or a[1] in rows:raise ValueError("object")
        v=names(a[2])
        if not v<=ats:raise ValueError("attribute")
        rows[a[1]]=v
    if set(rows)!=os:raise ValueError("complete incidence")
    return os,ats,rows,m[4]
def extent(a,rows,ats):
    if not a<=ats:raise ValueError("unknown attribute")
    return frozenset(o for o,b in rows.items() if a<=b)
def intent(o,rows,ats):
    if not o<=set(rows):raise ValueError("unknown object")
    return frozenset.intersection(ats,*(rows[x] for x in o))
def closure(a,rows,ats):return intent(extent(a,rows,ats),rows,ats)
def all_intents(rows,ats):
    a=tuple(sorted(ats))
    return {closure(frozenset(c),rows,ats) for k in range(len(a)+1) for c in combinations(a,k)}
