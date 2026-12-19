# SPDX-License-Identifier: Apache-2.0
"""Vieta relations, monotonic real polynomials and exact root expressions."""
from fractions import Fraction as F
import re
from mmlu_atoms import _clean
from mmlu_algebra import _poly,_op,_number
from mmlu_discrete import _number as numeric_word

def _coeff(s,var="x"):
    s=re.sub(r"(?<=[a-z])([2-9])(?!\d)",r"^\1",s)
    if "=" in s:
        a,b=s.split("=")
        p=_op(_poly(a),"-",_poly(b))
    else:p=_poly(s)
    if any(set(k)-{var} for k in p):raise ValueError
    return {len(k):v for k,v in p.items()}

def _value(c,tag,trace,v):
    hits=[]
    for i,s in enumerate(c):
        try:
            x=numeric_word(s)
            if x is None:x=_number(s)
            if x==v:hits.append(i)
        except (ValueError,ArithmeticError,TypeError,IndexError,KeyError):pass
    if len(hits)==1:return hits[0],"roots_"+tag,trace,str(v)

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(s) for s in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"(?:apply the graeffe's root squaring method to find the roots of the following equation (.+) correct to two decimals\. what's the sum of these roots|for the equation (.+), there are (\w+) roots\. what is the sum of the roots using newton-raphson method)",q):
        p=_coeff(m[1] or m[2]);n=max(p)
        if n>1 and (not m[3] or {"two":2,"three":3,"four":4,"five":5,"six":6}.get(m[3])==n):
            return _value(c,"sum",f"Vieta: sum of all roots counting multiplicities = -a_(n-1)/a_n; coefficients={p}",-p.get(n-1,0)/p[n])
    if m:=re.fullmatch(r"let ([a-z]) and ([a-z]) be the roots of the equation (.+)\. what is the value of 1/([a-z]) \+ 1/([a-z])",q):
        if len({m[1],m[2]})!=2 or {m[1],m[2]}!={m[4],m[5]}:return None
        p=_coeff(m[3])
        if max(p)==2 and p.get(0):
            return _value(c,"reciprocal_sum","Vieta: 1/r1+1/r2=(r1+r2)/(r1*r2)=-b/c",-p.get(1,0)/p[0])
    if m:=re.fullmatch(r"how many real roots does the polynomial (.+) have",q):
        p=_coeff(m[1]);n=max(p)
        # All odd powers, nonzero linear term, and all coefficients same sign.
        if n%2==1 and p.get(1) and all(k==0 or (k%2==1 and v*p[1]>0) for k,v in p.items()):
            return _value(c,"monotone","derivative has nonnegative even powers and strictly nonzero constant of common sign; odd degree crosses zero once",1)
    if m:=re.fullmatch(r"the polynomial x\^3 - ([a-z])x ([+-]) (\d+) has three real roots\. two of these roots sum to (-?\d+)\. what is \|\1\|",q):
        d=F(m[3])*(1 if m[2]=="+" else -1);third=-F(m[4])
        if third:
            a=(third**3+d)/third
            # Remaining roots have sum -third and product -d/third.
            if third**2+4*d/third>=0:
                return _value(c,"cubic_missing",f"Vieta sum=0, third={third}; polynomial(third)=0, A=(third^3+d)/third",abs(a))
    if m:=re.fullmatch(r"if the quartic x\^4 ([+-]) (\d+)x\^3 ([+-]) (\d+)x\^2 ([+-]) (\d+)x ([+-]) ([a-z]) has roots ([a-z]), ([a-z]), ([a-z]), and ([a-z]) such that ([a-z])([a-z])=([a-z])([a-z]), find ([a-z])",q):
        if m[8]!=m[17] or len(set(m.groups()[8:12]))!=4 or set(m.groups()[8:12])!=set(m.groups()[12:16]):return None
        def coef(sign,val):return F(val)*(1 if sign=="+" else -1)
        b,c_,d=coef(m[1],m[2]),coef(m[3],m[4]),coef(m[5],m[6])
        if b:
            # Factors (x²-u*x+p)(x²-v*x+p): d=bp, constant=p².
            v=(d/b)**2*(1 if m[7]=="+" else -1)
            return _value(c,"quartic_equal_products",f"equal pair products p; coefficient of x is p times coefficient of x^3; p={d/b}; constant=p²",v)
    if m:=re.fullmatch(r"the product of two of the four roots of the quartic equation x\^4 ([+-]) (\d+)x\^3 ([+-])([a-z])x\^?2 ([+-]) (\d+)x ([+-]) (\d+)=0 is (-?\d+)\. determine the value of \4",q):
        def coef(sign,val):return F(val)*(1 if sign=="+" else -1)
        b,d,e=coef(m[1],m[2]),coef(m[5],m[6]),coef(m[7],m[8]);p=F(m[9])
        if p and e and p!=e/p:
            qprod=e/p
            # u+v=-b, u*qprod+v*p=-d.
            u=(-d+b*p)/(qprod-p);v=-b-u
            actual=(p+qprod+u*v)*(1 if m[3]=="+" else -1)
            return _value(c,"quartic_pair_product",f"factor with pair products {p},{qprod}; pair sums {u},{v}; quadratic coefficient=p+q+uv",actual)
    if m:=re.fullmatch(r"let x_1 and x_2 be the roots of the equation (.+)\. compute \(x_1/\(x_2 \+ (\d+)\)\)\^2 \+ \(x_2/\(x_1 \+ (\d+)\)\)\^2",q):
        p=_coeff(m[1]);a,b=map(F,m.groups()[1:])
        if max(p)==2 and a==b:
            S=-p.get(1,0)/p[2];P=p.get(0,0)/p[2]
            denom=(P+a*S+a*a)**2
            if denom:
                # numerator (x1²+a*x1)^2+(x2²+a*x2)^2.
                s2=S*S-2*P;s3=S*s2-P*S;s4=S*s3-P*s2
                return _value(c,"symmetric_rational",f"Vieta S={S}, P={P}; power sums recurrence; denominator=(P+a*S+a²)²",(s4+2*a*s3+a*a*s2)/denom)
