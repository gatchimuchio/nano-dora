# SPDX-License-Identifier: Apache-2.0
"""Closed linear ODE boundary-value and Wronskian models."""
from fractions import Fraction as F
from math import isqrt, exp, log, sqrt, isclose
import re
from mmlu_discrete import _number

_NUM=r"(?:\d+(?:\.\d+)?)"
_SIGN=rf"[+-]?{_NUM}"
_COEFF=rf"([+-]?{_NUM}?)"

def _text(s):
    for a,b in ((r"\rightarrow","->"),(r"\to","->"),(r"\infty","inf"),(r"\left",""),(r"\right",""),(r"\quad"," "),("$",""),(r"^{\prime \prime}","''"),(r"^{\prime}","'"),("−","-")):
        s=s.replace(a,b)
    s=re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}",r"\1/\2",s)
    return " ".join(s.lower().split()).rstrip(" .?")

def _pick(c,rule,trace,value,tol=0):
    hits=[]
    for i,s in enumerate(c):
        v=_number(s)
        if v is not None and (isclose(v,value,rel_tol=tol,abs_tol=0) if tol else v==value):hits.append(i)
    if len(hits)==1:return hits[0],"ode_"+rule,trace,str(value)

def _coeff(s):
    return F(s+"1" if s in ("","+","-") else s)

def _linear(s):
    m=re.fullmatch(rf"{_COEFF}y''(?:{_COEFF}y')?([+-]{_NUM}?)y=0",s)
    if not m:raise ValueError
    a=_coeff(m[1]);b=_coeff(m[2]) if m[2] is not None else F(0);c=_coeff(m[3])
    if a==0:raise ValueError
    return a,b,c

def _roots(a,b,c):
    d=b*b-4*a*c
    if d<0:raise ValueError
    n,j=isqrt(d.numerator),isqrt(d.denominator)
    if n*n!=d.numerator or j*j!=d.denominator:raise ValueError
    z=F(n,j)
    return tuple(sorted(((-b-z)/(2*a),(-b+z)/(2*a))))

def infer(question,choices):
    q=_text(question); c=tuple(_text(s) for s in choices)
    q=re.sub(r"^\d+\. ","",q)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,AttributeError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"solve the initial value problem (.+?), y\(0\)=([^, ]+), y'\(0\)=([^, ]+)\. then find (\\[a-z]+) so that the solution approaches zero as t -> inf",q):
        a,b,d=_linear(m[1].replace(" ",""));r1,r2=_roots(a,b,d)
        if r1<0<=r2:
            # Coefficient of nondecaying root must vanish, including r2=0.
            if m[3]==m[4]:
                y0=F(m[2]); val=r1*y0
            elif m[2]==m[4]:
                yp=F(m[3]);val=yp/r1
            else:return None
            return _pick(c,"stable_mode",f"roots {r1},{r2}; nondecaying coefficient zero requires y'(0)={r1}y(0)",val)
    if m:=re.fullmatch(rf"consider the initial value problem (.+?), y\(0\)=({_SIGN}), y'\(0\)=({_SIGN}) *\. determine where the solution has the value zero",q):
        a,b,d=_linear(m[1].replace(" ",""));r1,r2=_roots(a,b,d);y0,yp=map(F,m.groups()[1:])
        if r1==r2 and yp-r1*y0:
            t=-y0/(yp-r1*y0)
            return _pick(c,"repeated_zero",f"y=e^({r1}t)[{y0}+({yp-r1*y0})t]; solve affine factor=0",t)
    if m:=re.fullmatch(rf"consider the initial value problem (.+?), y\(0\)=a>0, y'\(0\)=({_SIGN}) find the critical value of a that separates solutions that become negative from those that are always positive",q):
        a,b,d=_linear(m[1].replace(" ",""));r1,r2=_roots(a,b,d);yp=F(m[2])
        if r1==r2<0 and yp<0:
            return _pick(c,"positive_threshold",f"repeated root {r1}; y=e^(rt)(a+(y'0−ra)t); boundary y'0−ra=0",yp/r1)
    if m:=re.fullmatch(rf"find the value of y_0 for which the solution of the initial value problem y' *- *({_NUM}?) *y=({_SIGN}) *\+ *({_NUM}) *\\sin t, y\(0\)=y_0 remains finite as t -> inf",q):
        a=F(m[1] or 1);b=F(m[2]);d=F(m[3])
        if a>0:
            # y0=-integral_0^∞ e^(-at)(b+d sin t)dt
            return _pick(c,"bounded_forced",f"integrating factor e^(-{a}t), boundedness cancels initial amplitude; y0=−b/a−d/(a²+1)",-b/a-d/(a*a+1))
    if m:=re.fullmatch(rf"find (\\[a-z]+) so that the solution of the initial value problem x\^2 y'' *([+-]) *({_NUM}?) *y=0, y\(1\)=({_SIGN}), y'\(1\)=(\\[a-z]+) is bounded as x -> 0",q):
        if m[1]!=m[5]:return None
        d=F(m[3] or 1)*(1 if m[2]=='+' else -1);y1=F(m[4]);r1,r2=_roots(F(1),F(-1),d)
        if r1<0<=r2:
            return _pick(c,"euler_boundary",f"Euler powers satisfy r(r−1)+{d}=0; roots {r1},{r2}; exclude divergent mode x^{r1}",r2*y1)
    if m:=re.fullmatch(rf"if y_1 and y_2 are a fundamental set of solutions of t y'' *([+-]) *({_NUM}?) *y' *[+-] *t e\^t y=0 and if w\(y_1, y_2\)\(({_NUM})\)=({_SIGN}), find the value of w\(y_1, y_2\)\(({_NUM})\)",q):
        a=F(m[2] or 1)*(1 if m[1]=='+' else -1);x,w,y=map(F,m.groups()[2:])
        if min(x,y)>0 and a.denominator==1 and abs(a)<=30:
            return _pick(c,"abel_power",f"Abel identity W'=−({a}/t)W; W({y})=W({x})({x}/{y})^{a}",w*(x/y)**int(a))
    if m:=re.fullmatch(rf"if y_1 and y_2 are a fundamental set of solutions of t\^2 y'' *([+-]) *({_NUM}?) *y' *[+-] *\(({_NUM})\+t\) y=0 and if w\(y_1, y_2\)\(({_NUM})\)=({_SIGN}), find the value of w\(y_1, y_2\)\(({_NUM})\)",q):
        a=F(m[2] or 1)*(1 if m[1]=='+' else -1);x,w,y=map(F,m.groups()[3:])
        if min(x,y)>0:
            e=a*(1/y-1/x)
            if abs(e)<50:return _pick(c,"abel_inverse",f"Abel W'=−{a}/t² W; W2=W1 exp({e})",float(w)*exp(float(e)),.0005)
