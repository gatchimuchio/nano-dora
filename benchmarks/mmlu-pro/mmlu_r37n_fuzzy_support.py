# SPDX-License-Identifier: Apache-2.0
"""Finite fuzzy memberships with explicitly selected operators."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,result,vector_result
from mmlu_r35n_logic_support import NAME,bind_bool
from mmlu_r36n_criteria_support import NUM
from mmlu_r37n_argument_support import set_answer
from mmlu_r34n_constraints import guarded
def read(q):
    m=re.fullmatch(r"finite fuzzy sets: universe=\(([^()]+)\); memberships: (.+)\. (.+)",clean(q))
    if not m:return None
    u=tuple(x.strip() for x in m[1].split(","));ds={}
    if not 1<=len(u)<=100 or len(set(u))!=len(u) or not all(re.fullmatch(NAME,x) for x in u):raise ValueError("universe")
    for s in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\(([^()]+)\)\s*",s)
        if not a or a[1] in ds:raise ValueError("set")
        xs=tuple(x.strip() for x in a[2].split(","))
        if len(xs)!=len(u) or not all(re.fullmatch(NUM,x) for x in xs):raise ValueError("memberships")
        vs=tuple(F(x) for x in xs)
        if any(not 0<=v<=1 for v in vs):raise ValueError("membership range")
        ds[a[1]]=vs
    if not 1<=len(ds)<=12:raise ValueError("set count")
    return u,ds,m[3]
