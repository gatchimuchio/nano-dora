# SPDX-License-Identifier: Apache-2.0
"""Finite indivisible nonnegative additive goods and complete allocations."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean
from mmlu_r35n_logic_support import NAME,names
from mmlu_r36n_criteria_support import NUM
def read(q):
    m=re.fullmatch(r"goods allocation: goods=\(([^()]+)\); valuations: (.+?); allocation: (.+?)\. (.+)",clean(q))
    if not m:return None
    gs=tuple(x.strip() for x in m[1].split(","))
    if not 1<=len(gs)<=14 or len(gs)!=len(set(gs)) or not all(re.fullmatch(NAME,g) for g in gs):raise ValueError("goods")
    v={}
    for row in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\(([^()]+)\)\s*",row)
        if not a or a[1] in v:raise ValueError("valuation")
        xs=tuple(x.strip() for x in a[2].split(","))
        if len(xs)!=len(gs) or not all(re.fullmatch(NUM,x) for x in xs):raise ValueError("values")
        vs=tuple(map(F,xs))
        if any(x<0 for x in vs):raise ValueError("negative good")
        v[a[1]]=dict(zip(gs,vs))
    if not 2<=len(v)<=8:raise ValueError("agents")
    al={};assigned=set()
    for row in m[3].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=(\{{[^{{}}]*\}})\s*",row)
        if not a or a[1] not in v or a[1] in al:raise ValueError("owner")
        x=names(a[2])
        if x&assigned or not x<=set(gs):raise ValueError("overlap or unknown good")
        al[a[1]]=x;assigned.update(x)
    if assigned!=set(gs) or set(al)!=set(v):raise ValueError("incomplete allocation")
    return gs,v,al,m[4]
def value(v,a,bundle):return sum(v[a][g] for g in bundle)
