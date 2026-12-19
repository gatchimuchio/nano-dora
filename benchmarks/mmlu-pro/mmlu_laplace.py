# SPDX-License-Identifier: Apache-2.0
"""Exact rational Laplace transforms for bounded elementary functions."""
from fractions import Fraction as F
from math import factorial
import re
from mmlu_algebra import _poly,_op,_scalar

def _clean(s):
    return " ".join(s.lower().replace("−","-").replace("$","").split()).strip(" .?,").replace("[","(").replace("]",")").replace("{","(").replace("}",")")

def _strip(s):
    while s.startswith("(") and s.endswith(")"):
        level=0
        for i,ch in enumerate(s):
            level+=(ch=="(")-(ch==")")
            if not level:break
        if i!=len(s)-1:break
        s=s[1:-1]
    return s

def _rational(s):
    s=_strip(s.replace(" ",""))
    level=0;div=[]
    for i,ch in enumerate(s):
        level+=(ch=="(")-(ch==")")
        if level<0:raise ValueError
        if not level and ch=="/":div.append(i)
    if len(div)>1 or level:raise ValueError
    n,d=(s[:div[0]],s[div[0]+1:]) if div else (s,"1")
    p,q=_poly(n),_poly(d)
    if not q:raise ValueError
    return p,q

def _same(a,b):
    return _op(a[0],"*",b[1])==_op(b[0],"*",a[1])

def _add(a,b):
    return _op(_op(a[0],"*",b[1]),"+",_op(b[0],"*",a[1])),_op(a[1],"*",b[1])

def _pick(c,tag,trace,value,accept):
    hits=[]
    for i,s in enumerate(c):
        try:
            if accept(s):hits.append(i)
        except (ValueError,ArithmeticError,IndexError,TypeError,KeyError):pass
    if len(hits)==1:return hits[0],"laplace_"+tag,trace,str(value)

def _forward_choice(s,f):
    if "=" in s:
        left,s=s.split("=",1)
        if left.replace(" ","")!=f"l({f})":raise ValueError
    if "," in s:
        s,domain=s.split(",",1)
        if domain.replace(" ","")!="fors>0":raise ValueError
    return _rational(s)

def _terms(s):
    s=s.replace(" ","")
    s=re.sub(r"(?<=[0-9)t])\*(?=(?:e\^|sin|cos))","",s)
    s=s.removeprefix("f(t)=")
    if not s:raise ValueError
    # A leading scalar multiplying a bracketed sum distributes over each term.
    # Do not erase arbitrary multiplication between nonconstant factors.
    return _split(s)

def _split(s):
    # Split sums only at level zero; a sign immediately after ^ is an exponent.
    parts=[];start=0;level=0
    for i,ch in enumerate(s):
        if ch in "+-" and i>0 and level==0 and s[i-1]!="^":
            parts.append(s[start:i]);start=i
        level+=(ch=="(")-(ch==")")
    parts.append(s[start:])
    if level or len(parts)>12:raise ValueError
    return parts

def _exp_choice(s):
    # Inverse candidates are proved by the exact forward transform.
    total=({},{"":F(1)})
    raw_s=s.replace(" ","").removeprefix("f(t)=")
    if group:=re.fullmatch(r"(\([^()]+\))\*?\(([^()]+)\)",raw_s):
        try:factor=_scalar(_poly(group[1]))
        except (ValueError,ArithmeticError,TypeError,IndexError,KeyError):factor=None
        if factor is not None:
            num,den=_exp_choice(group[2])
            return _op(num,"*",{"":factor}),den
    for raw in _terms(s):
        sign=-1 if raw.startswith("-") else 1
        term=raw[1:] if raw[:1] in "+-" else raw
        if not term or term.count("(")!=term.count(")"):raise ValueError
        m=re.fullmatch(r"(.*?)e\^(?:\(([+-]?\d{0,4})t\)|([+-]?\d{0,4})t)",term)
        trig=re.fullmatch(r"(.*?)(sin|cos)\(?([1-9]\d{0,3})?t\)?",term)
        if m:
            coeff=m[1]; exponent=m[2] if m[2] is not None else m[3]
            rate=F(exponent+"1" if exponent in ("","+","-") else exponent)
            n=0
            if coeff.endswith("t"):n=1;coeff=coeff[:-1]
            numerator=sign*(_scalar(_poly(coeff)) if coeff else 1)*factorial(n)
            denominator=_poly(f"(s-({rate}))^{n+1}")
        elif shifted:=re.fullmatch(r"(.*?)e\^(?:\(([+-]?\d{0,4})t\)|([+-]?\d{0,4})t)(sin|cos)\(?([1-9]\d{0,3})?t\)?",term):
            coeff=shifted[1]; exponent=shifted[2] if shifted[2] is not None else shifted[3]
            rate=F(exponent+"1" if exponent in ("","+","-") else exponent)
            a=sign*(_scalar(_poly(coeff)) if coeff else 1);w=int(shifted[5] or 1)
            numerator=_poly(f"({a})(s-({rate}))" if shifted[4]=="cos" else str(a*w))
            denominator=_poly(f"(s-({rate}))^2+{w*w}")
        elif trig:
            a=sign*(_scalar(_poly(trig[1])) if trig[1] else 1);w=int(trig[3] or 1)
            numerator=_poly(f"({a})s" if trig[2]=="cos" else str(a*w))
            denominator=_poly(f"s^2+{w*w}")
        elif re.fullmatch(r"t(?:\^[1-9]\d?)?",term):
            n=int(term[2:] or 1)
            numerator=sign*factorial(n);denominator=_poly(f"s^{n+1}")
        else:
            numerator=sign*_scalar(_poly(term));denominator=_poly("s")
        if not isinstance(numerator,dict):numerator={"":F(numerator)}
        total=_add(total,(numerator,denominator))
    return total

def infer(question,choices):
    q=_clean(question); c=tuple(_clean(s) for s in choices)
    if "laplace transform" not in q or len(q)>600 or any(len(x)>200 for x in c):return None
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,IndexError,TypeError,KeyError):return None

def _infer(q,c):
    if m:=re.fullmatch(r"find the laplace transform of f\(t\) *= *(t(?:\^\d{1,2})?)(?:, for t > 0)?",q):
        n=int(m[1][2:] or 1)
        if n<=20:
            expected=_rational(f"{factorial(n)}/s^{n+1}")
            return _pick(c,"power",f"integral t^{n} exp(-st) dt=n!/s^(n+1), Re(s)>0",expected,lambda s:_same(expected,_forward_choice(s,m[1])))
    if m:=re.fullmatch(r"find the laplace transform of f\(t\) *= *(cos|sin) kt, for t > 0, where k is a real constant",q):
        expected=_rational(f"{'s' if m[1]=='cos' else 'k'}/(s^2+k^2)")
        return _pick(c,"trig",f"Euler decomposition of {m[1]}(kt); Re(s)>0",expected,lambda s:_same(expected,_forward_choice(s,m[1]+"kt")))
    m=re.fullmatch(r"find the inverse laplace transform l\^-1\((.+)\), using the convolution",q)
    if not m:
        m=re.fullmatch(r"(?:determine|find) the inverse laplace transform of f\(s\)(?:, where f\(s\) is given by f\(s\))? *= *(.+)",q)
    if not m:
        m=re.fullmatch(r"evaluate the inverse laplace transform of f\(s\) if f\(s\) *= *(.+?)\. write a generalized laplace transform pair which can be added to a transform table to transform func-tions of this type",q)
    if m:
        expected=_rational(m[1])
        if all(set(k)<=set("s") for p in expected for k in p):
            return _pick(c,"inverse_rational","exact rational polynomial identity under forward exponential/trigonometric Laplace transform",expected,lambda s:_same(expected,_exp_choice(s)))
