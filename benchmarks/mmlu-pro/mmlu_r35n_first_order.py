# SPDX-License-Identifier: Apache-2.0
"""Finite first-order logic with nested scoped quantifiers, equality and arbitrary bounded predicate arity."""
import ast,re
from mmlu_r35n_logic_support import NAME,names,boolean
from mmlu_model_support import clean
def read(q):
    m=re.fullmatch(r"finite first-order structure: domain=(\{[^{}]+\}); interpretation: (.+)\. (.+)",clean(q))
    if not m:return None
    dom=names(m[1]);ps={}
    if not 1<=len(dom)<=20:raise ValueError("domain")
    for raw in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME})/(\d)\s*=\s*\{{(.*)\}}\s*",raw)
        if not a or a[1] in ps or a[1] in {"forall","exists","unique","implies","iff","true","false","eq"}:raise ValueError("predicate name")
        ar=int(a[2]);s=a[3].strip();tuples=[]
        if not 1<=ar<=4:raise ValueError("arity")
        if s:
            if not re.fullmatch(r"\([^()]*\)(?:\s*,\s*\([^()]*\))*",s):raise ValueError("tuple syntax")
            for group in re.findall(r"\(([^()]*)\)",s):
                row=tuple(x.strip() for x in group.split(","))
                if len(row)!=ar or not set(row)<=dom:raise ValueError("tuple domain")
                tuples.append(row)
        if len(tuples)!=len(set(tuples)):raise ValueError("duplicate tuple")
        ps[a[1]]=(ar,set(tuples))
    if not 1<=len(ps)<=20:raise ValueError("predicate count")
    return dom,ps,m[3]
def formula(s,dom,ps,free=()):
    if len(s)>500:raise ValueError("length")
    root=ast.parse(s.strip(),mode="eval").body
    if sum(1 for _ in ast.walk(root))>100:raise ValueError("syntax size")
    def conv(n,scope,depth=0):
        if depth>20:raise ValueError("formula depth")
        def sub(t):return conv(t,scope,depth+1)
        def arg(t):
            if not isinstance(t,ast.Name) or t.id not in scope|dom:raise ValueError("unknown term")
            return t.id
        if isinstance(n,ast.Name) and n.id in ("true","false"):return ("literal",n.id=="true")
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.Not,ast.Invert)):return ("not",sub(n.operand))
        if isinstance(n,ast.BoolOp):return ("and" if isinstance(n.op,ast.And) else "or",*(sub(x) for x in n.values))
        if isinstance(n,ast.Compare) and len(n.ops)==1 and isinstance(n.ops[0],(ast.Eq,ast.NotEq)):
            f=("eq",arg(n.left),arg(n.comparators[0]))
            return ("not",f) if isinstance(n.ops[0],ast.NotEq) else f
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords:
            p=n.func.id;args=n.args
            if p in ("forall","exists","unique") and len(args)==2 and isinstance(args[0],ast.Name):
                v=args[0].id
                if not re.fullmatch(NAME,v) or v in scope|dom|set(ps)|{"true","false","exists","forall","unique","eq","iff","implies"}:raise ValueError("variable collision")
                if len(dom)**(len(scope)+1)>50000:raise ValueError("quantifier bound")
                return (p,v,conv(args[1],scope|{v},depth+1))
            if p in ("implies","iff") and len(args)==2:return (p,*(sub(x) for x in args))
            if p=="eq" and len(args)==2:return ("eq",*(arg(x) for x in args))
            if p in ps and len(args)==ps[p][0]:return ("predicate",p,*(arg(x) for x in args))
        raise ValueError("unsupported or unscoped formula")
    if set(free)&(dom|set(ps)|{"true","false","exists","forall","unique","eq","iff","implies"}) or not all(re.fullmatch(NAME,x) for x in free):raise ValueError("free variable")
    return conv(root,set(free))
def evaluate(t,dom,ps,w=None):
    def run(n,e):
        op,*a=n
        if op=="literal":return a[0]
        if op=="eq":return e.get(a[0],a[0])==e.get(a[1],a[1])
        if op=="predicate":return tuple(e.get(x,x) for x in a[1:]) in ps[a[0]][1]
        if op in ("forall","exists","unique"):
            vs=(run(a[1],{**e,a[0]:x}) for x in dom)
            return all(vs) if op=="forall" else any(vs) if op=="exists" else sum(vs)==1
        return boolean(op,tuple(run(x,e) for x in a))
    return run(t,w or {})
