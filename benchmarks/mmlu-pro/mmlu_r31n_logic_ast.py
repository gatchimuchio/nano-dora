# SPDX-License-Identifier: Apache-2.0
"""Bounded symbolic Boolean AST with explicit connective precedence."""
from itertools import product
import re
TOK=re.compile(r"\s*(<->|<=>|->|=>|[¬~!∧&∨|⊕→↔()]|\b(?:not|and|or|xor|implies|iff|true|false)\b|[A-Za-z][A-Za-z0-9_]{0,12})",re.I)
OPS={"<->":"iff","<=>":"iff","↔":"iff","iff":"iff","->":"imp","=>":"imp","→":"imp","implies":"imp","∧":"and","&":"and","and":"and","∨":"or","|":"or","or":"or","⊕":"xor","xor":"xor","¬":"not","~":"not","!":"not","not":"not"}
PRE={"iff":1,"imp":2,"or":3,"xor":4,"and":5}
def parse(raw):
    raw=raw.strip()
    if len(raw)>500:return None
    ts=[];i=0
    while i<len(raw):
        m=TOK.match(raw,i)
        if not m:return None
        ts.append(m[1]);i=m.end()
    if not 1<=len(ts)<=96:return None
    i=0
    def expr(minp=0,depth=0):
        nonlocal i
        if depth>24 or i>=len(ts):raise ValueError("invalid expression")
        t=ts[i];i+=1;op=OPS.get(t.lower())
        if op=="not":left=("not",expr(6,depth+1))
        elif t=="(":
            left=expr(0,depth+1)
            if i>=len(ts) or ts[i]!=")":raise ValueError("unbalanced")
            i+=1
        elif t.lower() in ("true","false"):left=("const",t.lower()=="true")
        elif re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,12}",t) and not op:left=("var",t)
        else:raise ValueError("invalid token")
        while i<len(ts):
            op=OPS.get(ts[i].lower())
            if op not in PRE or PRE[op]<minp:break
            i+=1;right=expr(PRE[op]+(0 if op=="imp" else 1),depth+1)
            left=(op,left,right)
        return left
    try:t=expr()
    except ValueError:return None
    return t if i==len(ts) else None
def variables(t):
    if t[0]=="var":return {t[1]}
    if t[0]=="const":return set()
    return set().union(*(variables(x) for x in t[1:]))
def truth(t,w):
    op=t[0]
    if op=="var":return w[t[1]]
    if op=="const":return t[1]
    if op=="not":return not truth(t[1],w)
    a,b=truth(t[1],w),truth(t[2],w)
    return {"and":a and b,"or":a or b,"xor":a!=b,"imp":not a or b,"iff":a==b}[op]
def worlds(ts,*,extra=()):
    ns=sorted(set().union(*(variables(t) for t in ts),set(extra)))
    if len(ns)>12:raise ValueError("truth table budget")
    return tuple(dict(zip(ns,r)) for r in product((False,True),repeat=len(ns)))
def formulas(raw):
    ps=tuple(parse(s) for s in re.split(r"\s*[;,]\s*",raw))
    return ps if 1<=len(ps)<=16 and None not in ps else ()
def valuation(raw):
    vals={}
    for x in re.split(r"[,;]\s*",raw.strip()):
        m=re.fullmatch(r"([A-Za-z][A-Za-z0-9_]{0,12})\s*=\s*(true|false|t|f|1|0)",x,re.I)
        if not m or m[1] in vals:return None
        vals[m[1]]=m[2].lower() in ("true","t","1")
    return vals
