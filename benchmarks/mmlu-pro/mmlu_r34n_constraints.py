# SPDX-License-Identifier: Apache-2.0
"""Exhaustive finite numeric CSP, with bounded typed predicates."""
from itertools import product
from math import prod
import ast,re
from mmlu_model_support import clean,number
from mmlu_structural_counterfactual import _expr,_evaluate,NAME
def read(q):
    m=re.fullmatch(r"finite constraint problem\s*:\s*domains\s*:\s*(.+?)[.;]\s*constraints\s*:\s*(.+)[.;]\s*(.+)",clean(q))
    if not m:return None
    ds={}
    for row in re.split(r"\s*;\s*",m[1]):
        x=re.fullmatch(rf"({NAME})\s*=\s*\{{([^{{}}]*)\}}",row)
        if not x or x[1] in ds or x[1] in ("true","false"):return None
        vals=tuple(number(v.strip()) for v in x[2].split(","))
        if not 1<=len(vals)<=20 or len(vals)!=len(set(vals)):return None
        ds[x[1]]=vals
    if not ds or len(ds)>10 or prod(map(len,ds.values()))>40000:return None
    ts=tuple(test(x,set(ds)) for x in re.split(r"\s*;\s*",m[2]))
    if not ts or len(ts)>24 or None in ts:return None
    return ds,ts,m[3]
def expression(raw,names):
    t=_expr(raw)
    if not {a.id for a in ast.walk(t) if isinstance(a,ast.Name)}<=names|{"true","false"}:raise ValueError("unknown variable")
    return t
def test(raw,names):
    x=re.fullmatch(r"all different\(([^()]*)\)",raw)
    if x:
        ns=tuple(n.strip() for n in x[1].split(","))
        if len(ns)<2 or len(ns)!=len(set(ns)) or not set(ns)<=names:return None
        return lambda w:len({w[n] for n in ns})==len(ns)
    t=expression(raw,names)
    def pred(w):
        a=_evaluate(t,w)
        if type(a)!=bool:raise ValueError("predicate type")
        return a
    return pred
def models(ds,ts):
    ns=tuple(sorted(ds));out=[]
    for a in product(*(ds[n] for n in ns)):
        w=dict(zip(ns,a))
        if all(tuple(t(w) for t in ts)):out.append(w)
    return tuple(out)
def source(q):
    r=read(q)
    if r is None:return None
    ds,ts,target=r;return ds,models(ds,ts),target
def guarded(fn):
    from functools import wraps
    @wraps(fn)
    def run(q,c):
        if not isinstance(q,str) or len(q)>7000 or not 2<=len(c)<=26:return None
        try:return fn(q,c)
        except (ValueError,TypeError,ArithmeticError,KeyError,IndexError,SyntaxError,re.error):return None
    return run
