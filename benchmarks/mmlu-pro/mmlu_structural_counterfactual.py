# SPDX-License-Identifier: Apache-2.0
"""Deterministic structural causal models with context-preserving interventions.

A recursive structural model is evaluated in dependency order. Interventions
replace equations (not observational conditioning); exogenous values remain
fixed. Typed binary and exact rational arithmetic are intentionally separate.
"""
import ast
import re
from fractions import Fraction as F
from mmlu_model_support import clean,number,result,NUM
NAME=r"[a-z][a-z0-9_]{0,23}"
def _expr(raw):
    if len(raw)>250:raise ValueError("expression bound")
    tree=ast.parse(raw.replace("^","**"),mode="eval").body
    if sum(1 for _ in ast.walk(tree))>80:raise ValueError("AST bound")
    return tree
def _evaluate(t,env):
    if isinstance(t,ast.Name):
        if t.id=="true":return True
        if t.id=="false":return False
        return env[t.id]
    if isinstance(t,ast.Constant):
        if type(t.value) not in (int,float):raise ValueError("constant type")
        return number(str(t.value))
    if isinstance(t,ast.UnaryOp):
        a=_evaluate(t.operand,env)
        if isinstance(t.op,ast.Not) and type(a)==bool:return not a
        if isinstance(t.op,ast.USub) and type(a)==F:return -a
        if isinstance(t.op,ast.UAdd) and type(a)==F:return a
        raise ValueError("operand type")
    if isinstance(t,ast.BinOp):
        a,b=_evaluate(t.left,env),_evaluate(t.right,env)
        if not type(a)==type(b)==F:raise ValueError("arithmetic type")
        if isinstance(t.op,ast.Add):v=a+b
        elif isinstance(t.op,ast.Sub):v=a-b
        elif isinstance(t.op,ast.Mult):v=a*b
        elif isinstance(t.op,ast.Div):v=a/b
        elif isinstance(t.op,ast.Pow) and b.denominator==1 and abs(b)<=8:v=a**int(b)
        else:raise ValueError("operation")
        if abs(v)>10**18 or v.denominator>10**18:raise ValueError("arithmetic bound")
        return v
    if isinstance(t,ast.BoolOp):
        vals=[_evaluate(x,env) for x in t.values]
        if not all(type(x)==bool for x in vals):raise ValueError("boolean type")
        if isinstance(t.op,ast.And):return all(vals)
        if isinstance(t.op,ast.Or):return any(vals)
    if isinstance(t,ast.Compare) and len(t.ops)==1:
        a,b=_evaluate(t.left,env),_evaluate(t.comparators[0],env)
        if type(a)!=type(b):raise ValueError("compare type")
        op=t.ops[0]
        if isinstance(op,ast.Eq):return a==b
        if isinstance(op,ast.NotEq):return a!=b
        if type(a)!=F:raise ValueError("compare type")
        if isinstance(op,ast.Lt):return a<b
        if isinstance(op,ast.LtE):return a<=b
        if isinstance(op,ast.Gt):return a>b
        if isinstance(op,ast.GtE):return a>=b
    raise ValueError("unsupported structural operation")
def _literal(raw):
    if raw in ("true","false"):return raw=="true"
    return number(raw)
def _bindings(raw,expressions=False):
    out={}
    for part in re.split(r"\s*[;,]\s*",raw):
        m=re.fullmatch(rf"\s*({NAME})\s*=\s*(.+)\s*",part)
        if not m or m[1] in out or m[1] in ("true","false"):raise ValueError("assignment")
        out[m[1]]=_expr(m[2]) if expressions else _literal(m[2])
    if not 1<=len(out)<=25:raise ValueError("model budget")
    return out
def solve(equations,context,intervention):
    if set(equations)&set(context) or not set(intervention)<=set(equations|context):raise ValueError("role conflict")
    base=dict(context);base.update(intervention)
    pending={x:t for x,t in equations.items() if x not in intervention}
    order=[]
    # Validate original dependencies before cutting arrows. Interventions
    # cannot excuse a cyclic or underspecified model.
    names=set(context)
    todo=dict(equations)
    while todo:
        ready=[x for x,t in todo.items() if {n.id for n in ast.walk(t) if isinstance(n,ast.Name)}<=names|{"true","false"}]
        if not ready:raise ValueError("cycle or unknown exogenous value")
        for x in ready:names.add(x);order.append(x);todo.pop(x)
    for x in order:
        if x in pending:base[x]=_evaluate(pending[x],base)
    return base
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(?:structural causal model|deterministic causal model|structural equations)\s*:\s*(.+?)[.;]\s*(?:fixed context|exogenous context|exogenous values|context)\s*:\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    try:
        eq=_bindings(m[1],True);ctx=_bindings(m[2]);target=m[3]
        observed=solve(eq,ctx,{})
        p=re.fullmatch(rf"(?:what is|calculate|find) (?:the )?(?:counterfactual value of |interventional value of |value of )?({NAME}) (?:under intervention|after setting|if we intervene to set|under do\()\s*(.+?)(?:\))?",target)
        if p:
            name=p[1];do=_bindings(p[2])
            if name not in observed or any(type(v)!=type(observed[x]) for x,v in do.items()):return None
            value=solve(eq,ctx,do)[name];rule="structural_intervention";trace="replace only intervened equations; evaluate remaining equations in original fixed exogenous context"
        else:
            p=re.fullmatch(rf"(?:what is|calculate) (?:the )?(?:total effect|counterfactual change) (?:on|in) ({NAME}) (?:of|from) (?:setting |changing )?({NAME}) from ({NUM}) to ({NUM})",target)
            if not p or p[1] not in observed or p[2] not in observed or type(observed[p[1]])!=F or type(observed[p[2]])!=F:return None
            a,b=number(p[3]),number(p[4]);y,x=p[1],p[2]
            value=solve(eq,ctx,{x:b})[y]-solve(eq,ctx,{x:a})[y];rule="structural_total_effect";trace="compare two interventions within the identical context, including all downstream directed paths"
        if type(value)==bool:
            label="true" if value else "false"
            hits=[i for i,c in enumerate(choices) if clean(c)==label]
            return (hits[0],rule,trace,label) if len(hits)==1 else None
        return result(rule,trace,value,choices)
    except (ValueError,KeyError,SyntaxError,ZeroDivisionError,OverflowError):return None
