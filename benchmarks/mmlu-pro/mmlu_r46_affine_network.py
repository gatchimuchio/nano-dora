# SPDX-License-Identifier: Apache-2.0
"""Exact partial affine closure for linked authored nonlinear laws.

After substituting observed quantities, a rational relation may reduce to an
affine cross-multiplied equation (e.g. known profit margin links revenue and
profit). Only equations proved to be affine are emitted; no linearization or
numeric derivative is used. Final network verification rejects poles and
nonlinear inconsistency.
"""
from fractions import Fraction as F
import ast
from mmlu_r45_quantitative_core import run_expr
from mmlu_r46_inverse_core import uses,exact

DEGREE=3
TERMS=256
BITS=2048
ZERO={}
ONE={():F(1)}

def clean(p):
    p={x:F(v) for x,v in p.items() if v}
    if len(p)>TERMS or any(len(k)>DEGREE or max(v.numerator.bit_length(),v.denominator.bit_length())>BITS for k,v in p.items()):
        raise ValueError("affine conversion budget")
    return p

def add(a,b,sign=1):
    p=dict(a)
    for k,v in b.items():p[k]=p.get(k,F(0))+sign*v
    return clean(p)

def mul(a,b):
    if len(a)*len(b)>TERMS*4:raise ValueError("affine expansion budget")
    p={}
    for x,v in a.items():
        for y,w in b.items():
            k=tuple(sorted(x+y));p[k]=p.get(k,F(0))+v*w
    return clean(p)

def c(v):return clean({():exact(v)})
def symbol(x):return {(x,):F(1)}

def rational(a,b):
    if not b:raise ValueError("zero denominator")
    return clean(a),clean(b)

def ra(a,b,sign=1):
    return rational(add(mul(a[0],b[1]),mul(b[0],a[1]),sign),mul(a[1],b[1]))

def rm(a,b):
    return rational(mul(a[0],b[0]),mul(a[1],b[1]))

def rp(a,n):
    if abs(n)>DEGREE:raise ValueError("power expansion budget")
    if n<0:a=rational(a[1],a[0]);n=-n
    r=(ONE,ONE)
    for _ in range(n):r=rm(r,a)
    return r

def build(node,known,unknown):
    active=any(uses(node,k) for k in unknown)
    if not active:return c(run_expr(node,known)),ONE
    if isinstance(node,ast.Name) and node.id in unknown:return symbol(node.id),ONE
    if isinstance(node,ast.UnaryOp):
        a=build(node.operand,known,unknown)
        if isinstance(node.op,ast.UAdd):return a
        if isinstance(node.op,ast.USub):return rational(mul(c(-1),a[0]),a[1])
    if isinstance(node,ast.IfExp):
        if any(uses(node.test,k) for k in unknown):raise ValueError("unknown condition")
        return build(node.body if run_expr(node.test,known) else node.orelse,known,unknown)
    if isinstance(node,ast.BinOp):
        a=build(node.left,known,unknown)
        if isinstance(node.op,ast.Pow):
            if any(uses(node.right,k) for k in unknown):raise ValueError("unknown exponent")
            x=exact(run_expr(node.right,known))
            if x.denominator!=1:raise ValueError("fractional exponent")
            return rp(a,int(x))
        b=build(node.right,known,unknown)
        if isinstance(node.op,ast.Add):return ra(a,b)
        if isinstance(node.op,ast.Sub):return ra(a,b,-1)
        if isinstance(node.op,ast.Mult):return rm(a,b)
        if isinstance(node.op,ast.Div):return rm(a,rational(b[1],b[0]))
    raise ValueError("not a bounded rational relation")

def equation(model,stage,values):
    """One necessary affine equation from a typed model, or no equation."""
    try:
        known={k:exact(values[stage,k]) for k in model.inputs if (stage,k) in values}
        unknown=set(model.inputs)-set(known)
        a,b=build(model.expr,known,unknown)
        out=c(values[stage,"out"]) if (stage,"out") in values else symbol("out")
        p=add(mul(out,b),a,-1)
        if any(len(k)>1 for k in p):return None
        return {(stage,k[0]):v for k,v in p.items() if k},-p.get((),F(0))
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError):
        return None

def eq_link(a,b,f,values):
    # b = f*a. Exact known values are substituted; approximate links are
    # already handled by the ordinary propagation and never enter elimination.
    try:
        d={};rhs=F(0)
        for field,k in ((a,f),(b,-F(1))):
            if field in values:rhs-=k*exact(values[field])
            else:d[field]=k
        return d,rhs
    except ValueError:return None

def eliminate(forms,unknown):
    unknown=tuple(sorted(unknown))
    if not unknown or len(unknown)>64 or len(forms)>80:return {}
    n=len(unknown);rows=[]
    for d,rhs in forms:
        if not set(d)<=set(unknown):raise ValueError("unsubstituted known")
        row=[d.get(k,F(0)) for k in unknown]+[rhs]
        if any(row):rows.append(row)
    i=0;pivots=[]
    def b(x):
        x=F(x)
        if max(x.numerator.bit_length(),x.denominator.bit_length())>BITS:raise ValueError("elimination budget")
        return x
    for j in range(n):
        k=next((k for k in range(i,len(rows)) if rows[k][j]),None)
        if k is None:continue
        rows[i],rows[k]=rows[k],rows[i]
        s=rows[i][j];rows[i]=[b(v/s) for v in rows[i]]
        for k in range(len(rows)):
            if k==i:continue
            s=rows[k][j]
            if s:rows[k]=[b(a-s*v) for a,v in zip(rows[k],rows[i])]
        pivots.append(j);i+=1
        if i==len(rows):break
    if any(not any(row[:-1]) and row[-1] for row in rows):raise ValueError("inconsistent affine equations")
    return {unknown[j]:rows[i][-1] for i,j in enumerate(pivots) if sum(bool(x) for x in rows[i][:-1])==1}

def discover(models,edges,roles,values):
    unknown=set(roles)-set(values)
    if not unknown:return {}
    forms=[]
    for n,m in sorted(models.items()):
        e=equation(m,n,values)
        if e is not None:forms.append(e)
    for a,b,f in edges:
        e=eq_link(a,b,f,values)
        if e is not None:forms.append(e)
    return eliminate(forms,unknown)
