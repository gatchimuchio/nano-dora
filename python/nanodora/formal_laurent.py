# SPDX-License-Identifier: Apache-2.0
"""Bounded exact Laurent-polynomial arithmetic on explicit mathematical expressions."""
from fractions import Fraction as F
import math
import re

def latex(raw):
    """Normalize balanced TeX groups without evaluating arbitrary text."""
    s=raw.strip().replace('$','').replace('−','-')
    replacements={'\\left':'','\\right':'','\\,':'','\\!':'','\\;':'','\\times':'*','\\cdot':'*',
                  '\\varepsilon_{0}':'eps0','\\epsilon_{0}':'eps0','\\hbar':'hbar','\\pi':'pi','\\Delta':'Delta'}
    for a,b in replacements.items():s=s.replace(a,b)
    def group(i,depth):
        if depth>12 or i>=len(s) or s[i]!='{':raise ValueError('expected bounded group')
        out=[];i+=1
        while i<len(s) and s[i]!='}':
            v,i=item(i,depth+1);out.append(v)
        if i==len(s):raise ValueError('unclosed group')
        return ''.join(out),i+1
    def item(i,depth):
        if depth>12:raise ValueError('nesting')
        if s.startswith('\\frac',i):
            a,k=group(i+5,depth);b,k=group(k,depth)
            return '(('+a+')/('+b+'))',k
        if s.startswith('\\sqrt',i):
            a,k=group(i+5,depth)
            return 'sqrt('+a+')',k
        if s[i]=='{':
            a,k=group(i,depth)
            return '('+a+')',k
        if s[i]=='\\':raise ValueError('unsupported TeX control')
        return {'[':'(',']':')'}.get(s[i],s[i]),i+1
    out=[];i=0
    while i<len(s):
        if len(s)>600:raise ValueError('expression length')
        a,i=item(i,0);out.append(a)
    return ''.join(out).replace(' ','').replace('\n','')


def add(a,b,sign=1):
    out=dict(a)
    for k,c in b.items():
        out[k]=out.get(k,F(0))+sign*c
        if not out[k]:del out[k]
    if len(out)>128:raise ValueError('term count')
    return out


def mul(a,b):
    out={}
    for i,x in a.items():
        for j,y in b.items():
            k=tuple(p+q for p,q in zip(i,j))
            if any(abs(p)>20 for p in k):raise ValueError('exponent bound')
            out[k]=out.get(k,F(0))+x*y
    out={k:c for k,c in out.items() if c}
    if len(out)>128:raise ValueError('term count')
    return out


def power(a,b,zero):
    if b.denominator==1 and 0<=b<=10:
        out={zero:F(1)}
        for _ in range(int(b)):out=mul(out,a)
        return out
    if len(a)!=1:raise ValueError('only monomials support nonpositive or fractional powers')
    (k,c),=a.items()
    if abs(b)>10 or not c:raise ValueError('power domain')
    if b.denominator==2:
        if c<0:raise ValueError('real square root required')
        u,v=math.isqrt(c.numerator),math.isqrt(c.denominator)
        if (u*u,v*v)!=(c.numerator,c.denominator):raise ValueError('irrational coefficient')
        k=tuple(p/2 for p in k);c=F(u,v);b*=2
    if b.denominator!=1:raise ValueError('power denominator')
    return {tuple(p*b for p in k):c**int(b)}


def polynomial(source,variables):
    """Convert supported +,-,*,/, integer powers and monomial square roots to exact terms."""
    expr=latex(source)
    names=tuple(sorted(variables,key=len,reverse=True))
    if len(set(variables))!=len(variables) or not 1<=len(variables)<=12:raise ValueError('variables')
    z=(F(0),)*len(variables)
    pattern=re.compile(r'(?:\d+(?:\.\d*)?|\.\d+)|sqrt|'+ '|'.join(map(re.escape,names)) +r'|[+*/^()\-]')
    tokens=[];idx=0
    while idx<len(expr):
        m=pattern.match(expr,idx)
        if not m:raise ValueError('unsupported token')
        tokens.append(m[0]);idx=m.end()
    if not tokens or len(tokens)>160:raise ValueError('token count')
    pos=0
    def peek():return tokens[pos] if pos<len(tokens) else None
    def take():
        nonlocal pos
        if pos>=len(tokens):raise ValueError('missing token')
        p=tokens[pos];pos+=1;return p
    def expect(t):
        if take()!=t:raise ValueError('unexpected token')
    def atomic(depth):
        if depth>16:raise ValueError('nesting')
        t=take()
        if t=='(':
            result=exprsum(depth+1);expect(')');return result
        if t=='sqrt':
            expect('(');arg=exprsum(depth+1);expect(')');return power(arg,F(1,2),z)
        if t in variables:
            k=list(z);k[variables.index(t)]=F(1);return {tuple(k):F(1)}
        if re.fullmatch(r'(?:\d+(?:\.\d*)?|\.\d+)',t):
            a=F(t);return {z:a} if a else {}
        raise ValueError('atom')
    def powered(depth):
        a=atomic(depth)
        if peek()=='^':
            take();b=unary(depth+1)
            if any(k!=z for k in b):raise ValueError('constant power required')
            a=power(a,b.get(z,F(0)),z)
        return a
    def unary(depth):
        if depth>16:raise ValueError('nesting')
        if peek() in ('+','-'):
            sign=-1 if take()=='-' else 1
            return {k:sign*c for k,c in unary(depth+1).items()}
        return powered(depth)
    def term(depth):
        a=unary(depth)
        while peek() is not None and peek() not in ('+', '-', ')'):
            t=peek()
            if t=='*':take();a=mul(a,unary(depth))
            elif t=='/':take();a=mul(a,power(unary(depth),F(-1),z))
            elif t=='^':raise ValueError('unexpected power')
            else:a=mul(a,unary(depth)) # conventional implicit multiplication
        return a
    def exprsum(depth):
        a=term(depth)
        while peek() in ('+','-'):
            sign=1 if take()=='+' else -1;a=add(a,term(depth),sign)
        return a
    out=exprsum(0)
    if pos!=len(tokens):raise ValueError('trailing input')
    return out
