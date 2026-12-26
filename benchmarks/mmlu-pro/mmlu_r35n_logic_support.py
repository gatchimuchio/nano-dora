# SPDX-License-Identifier: Apache-2.0
"""Bounded propositional syntax with explicitly declared modal operators."""
import ast,re
from mmlu_model_support import clean
NAME=r"[a-z][a-z0-9_]{0,15}"
def names(raw):
    if not re.fullmatch(r"\{[^{}]*\}",raw.strip()):raise ValueError("set syntax")
    body=raw.strip()[1:-1].strip()
    if not body:return frozenset()
    ns=tuple(x.strip() for x in body.split(","))
    if len(ns)!=len(set(ns)) or not all(re.fullmatch(NAME,x) for x in ns):raise ValueError("unique named set")
    return frozenset(ns)
def edges(raw,ns):
    if not re.fullmatch(r"\{[^{}]*\}",raw.strip()):raise ValueError("edge set")
    body=raw.strip()[1:-1].strip()
    if not body:return frozenset()
    es=[]
    for x in body.split(","):
        m=re.fullmatch(rf"\s*({NAME})\s*->\s*({NAME})\s*",x)
        if not m or not set(m.groups())<=ns:raise ValueError("edge endpoint")
        es.append(m.groups())
    if len(es)!=len(set(es)):raise ValueError("duplicate edge")
    return frozenset(es)
def valuation(raw,ns,parser=names):
    d={}
    for x in re.split(r"\s*;\s*",raw.strip()):
        m=re.fullmatch(rf"({NAME})\s*=\s*(\{{[^{{}}]*\}})",x)
        if not m or m[1] in d or m[1] in ("true","false"):raise ValueError("valuation")
        vs=parser(m[2])
        if not vs<=ns:raise ValueError("unknown world")
        d[m[1]]=vs
    if not 1<=len(d)<=20:raise ValueError("valuation size")
    return d
def formula(raw,atoms,ops,agents=()):
    if len(raw)>500:raise ValueError("formula size")
    tree=ast.parse(raw.strip(),mode="eval").body
    if sum(1 for _ in ast.walk(tree))>100:raise ValueError("formula size")
    def conv(t,depth=0):
        if depth>24:raise ValueError("depth")
        f=lambda a:conv(a,depth+1)
        if isinstance(t,ast.Name):
            if t.id in ("true","false"):return ("constant",t.id=="true")
            if t.id in atoms:return ("atom",t.id)
            raise ValueError("unknown proposition")
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,(ast.Not,ast.Invert)):return ("not",f(t.operand))
        if isinstance(t,ast.BoolOp) and isinstance(t.op,(ast.And,ast.Or)):
            return ("and" if isinstance(t.op,ast.And) else "or",*(f(x) for x in t.values))
        if isinstance(t,ast.BinOp) and isinstance(t.op,(ast.BitAnd,ast.BitOr,ast.BitXor)):
            return ({ast.BitAnd:"and",ast.BitOr:"or",ast.BitXor:"xor"}[type(t.op)],f(t.left),f(t.right))
        if isinstance(t,ast.Call) and isinstance(t.func,ast.Name) and not t.keywords:
            n=t.func.id
            if n=="know" and n in ops and len(t.args)==2 and isinstance(t.args[0],ast.Name) and t.args[0].id in agents:
                return ("know",t.args[0].id,f(t.args[1]))
            arity={"implies":2,"iff":2,**ops}.get(n)
            if arity and n!="know" and len(t.args)==arity:return (n,*(f(x) for x in t.args))
        raise ValueError("unsupported formula")
    return conv(tree)
def boolean(op,vals):
    if op=="not":return not vals[0]
    if op=="and":return all(vals)
    if op=="or":return any(vals)
    if op=="xor":return vals[0]!=vals[1]
    if op=="implies":return not vals[0] or vals[1]
    if op=="iff":return vals[0]==vals[1]
    raise ValueError("unsupported Boolean operation")
def bind_bool(choices,v,rule,trace):
    labels=("yes","true") if v else ("no","false")
    hits=[i for i,c in enumerate(choices) if clean(c) in labels]
    if len(hits)==1:return hits[0],rule,trace,str(v).lower()
    return None
def bind_text(choices,values,rule,trace):
    hits=[i for i,c in enumerate(choices) if clean(c) in values]
    if len(hits)==1:return hits[0],rule,trace,clean(choices[hits[0]])
    return None
