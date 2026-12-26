# SPDX-License-Identifier: Apache-2.0
"""Explicit finite joint probability law with rational support masses."""
import re
from fractions import Fraction as F
from collections import defaultdict
from mmlu_model_support import clean
from mmlu_r35n_game_matrix import NUM
from mmlu_r35n_logic_support import NAME
def read(q):
    m=re.fullmatch(r"joint distribution: variables=\(([^()]+)\); masses: (.+)\. (.+)",clean(q))
    if not m:return None
    ns=tuple(x.strip() for x in m[1].split(","))
    if not 1<=len(ns)<=8 or len(set(ns))!=len(ns) or not all(re.fullmatch(NAME,n) and n not in {"true","false"} for n in ns):raise ValueError("variables")
    d={}
    for x in m[2].split(";"):
        a=re.fullmatch(rf"\s*\(([^()]+)\)\s*=\s*({NUM})\s*",x)
        if not a:raise ValueError("mass")
        fields=tuple(v.strip() for v in a[1].split(","))
        if not all(re.fullmatch(NUM,v) for v in fields):raise ValueError("support coordinate")
        vs=tuple(F(v) for v in fields)
        w=F(a[2])
        if len(vs)!=len(ns) or vs in d or w<=0:raise ValueError("invalid support row")
        d[vs]=w
    if not 1<=len(d)<=500 or sum(d.values())!=1:raise ValueError("not normalized")
    return ns,tuple((dict(zip(ns,vs)),w) for vs,w in d.items()),m[3]
def mass(rows,pred):return sum(w for env,w in rows if pred(env))
def average(rows,f):return sum(w*f(env) for env,w in rows)
def grouping(rows,keys):
    groups=defaultdict(list)
    for env,w in rows:groups[tuple(env[k] for k in keys)].append((env,w))
    return groups
def expectation(rows,f):
    den=sum(w for _,w in rows)
    if den==0:raise ValueError("zero condition mass")
    return average(rows,f)/den

def expression(raw,ns):
    import ast
    from mmlu_r34n_constraints import expression as base
    t=base(raw,ns)
    src=raw.replace("^","**")
    for n in ast.walk(t):
        if isinstance(n,ast.Constant):
            token=ast.get_source_segment(src,n)
            if type(n.value) not in (int,float) or not token or not re.fullmatch(r"\d{1,12}(?:\.\d{1,12})?",token):
                raise ValueError("bounded exact literal")
            if F(token)!=F(str(n.value)):raise ValueError("lossy float literal")
    return t

def test(raw,ns):
    from mmlu_r34n_constraints import test as base,_evaluate
    if re.fullmatch(r"all different\([^()]*\)",raw):return base(raw,ns)
    t=expression(raw,ns)
    def f(w):
        v=_evaluate(t,w)
        if type(v)!=bool:raise ValueError("predicate type")
        return v
    return f
