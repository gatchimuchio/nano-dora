# SPDX-License-Identifier: Apache-2.0
"""Bounded theoretical ideal-mixture and first-order decay calculations."""
from fractions import Fraction
from math import exp, log, isfinite
import re
from mmlu_atoms import _clean, _N

_SIGN=rf"[+-]?{_N}"
_TIME=r"(?:s|seconds?|min(?:utes?)?|h(?:ours?)?)"
_MASS=r"(?:mg|g|kg)"

def _time(s):
    return 1 if s.startswith("s") else 60 if s.startswith("m") else 3600

def _mass(s):
    return {"mg":.001,"g":1,"kg":1000}[s]

def _rounded(raw, value, scale=1):
    # Match the precision explicitly displayed in the option. The small
    # numerical slack only handles floating-point representation of a tie.
    if not isfinite(value):
        return False
    mantissa, _, exponent=raw.lower().partition("e")
    digits=len(mantissa.partition(".")[2])
    step=10.**(int(exponent or "0")-digits)*scale
    return abs(float(raw)*scale-value)<=step*(.5+1e-9)

def _pick(c,rule,trace,value,pattern,scale=lambda m:1):
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(pattern,s)
        if m and _rounded(m[1],value,scale(m)):
            hits.append(i)
    if len(hits)==1:
        return hits[0],"solution_"+rule,trace,format(value,".12g")

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(s) for s in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,AttributeError):return None

def _infer(q,c):
    if m:=re.fullmatch(rf"the specific rate constant, k, for a certain first-order reaction is ({_N}) ({_TIME})\^?-1\. what mass of a ({_N}) ({_MASS}) sample of starting material will remain after ({_N}) ({_TIME})",q):
        k=float(m[1])/_time(m[2]);initial=float(m[3])*_mass(m[4]);t=float(m[5])*_time(m[6])
        if k>0 and initial>0 and t>=0:
            return _pick(c,"decay_mass",f"first order m=m0 exp(-kt); m0={initial} g; k={k} s^-1; t={t} s",initial*exp(-k*t),rf"({_N}) ({_MASS})",lambda m:_mass(m[2]))
    if m:=re.fullmatch(rf"a first-order reaction has a half-life of ({_N}) ({_TIME})\. what is the rate constant for this reaction",q):
        t=float(m[1])*_time(m[2])
        if t>0:
            return _pick(c,"half_life",f"first order k=ln(2)/t_half; t={t} s",log(2)/t,rf"({_N}) ({_TIME})\^?(?:\{{-1\}}|-1)",lambda m:1/_time(m[2]))
    if m:=re.fullmatch(rf"a mixture of ([a-z]+) and ([a-z]+) is prepared with a mole fraction of ([a-z]+) of ({_N})\. if a small change in the mixture composition results in an (increase|decrease) in the chemical potential of ([a-z]+) by ({_N}) j mol\^\{{-1\}}, by how much will the chemical potential of ([a-z]+) change",q):
        a,b,known=m[1],m[2],m[3];x=Fraction(m[4]);direction,changed,asked=m[5],m[6],m[8]
        if a!=b and {changed,asked}=={a,b} and known in (a,b) and 0<x<1:
            x_changed=x if known==changed else 1-x
            delta=Fraction(m[7])*(1 if direction=="increase" else -1)
            v=-x_changed*delta/(1-x_changed)
            return _pick(c,"gibbs_duhem",f"at constant T,P: x1 dmu1 + x2 dmu2=0; x_changed={x_changed}; dmu={delta} J/mol",float(v),rf"({_SIGN}) j mol\^\{{-1\}}")
    if m:=re.fullmatch(rf"the vapor pressures of pure ([a-z]+) and ([a-z]+) at ({_N})°c are ({_N}) and ({_N}) *torr, respectively\. calculate \(a\) the partial pressures of ([a-z]+) and ([a-z]+), \(b\) the total vapor pressure of the solution, and \(c\) the mole fraction of ([a-z]+) in the vapor above a solution with ({_N}) mole fraction ([a-z]+)",q):
        a,b=m[1],m[2];p_a0,p_b0=map(Fraction,(m[4],m[5]));known=m[10];vap=m[8]
        if a!=b and (m[6],m[7])==(a,b) and known in (a,b) and vap in (a,b):
            x=Fraction(m[9]);x_b=x if known==b else 1-x
            if 0<x_b<1 and min(p_a0,p_b0)>0:
                p_a=(1-x_b)*p_a0;p_b=x_b*p_b0;total=p_a+p_b;y=(p_a if vap==a else p_b)/total
                pattern=rf"p_{a}=({_N}) *torr, p_{b}=({_N}) *torr, p_total=({_N}) *torr, x_{vap},vap=({_N})"
                values=(p_a,p_b,total,y);hits=[]
                for i,s in enumerate(c):
                    item=re.fullmatch(pattern,s)
                    if item and all(_rounded(raw,float(v)) for raw,v in zip(item.groups(),values)):
                        hits.append(i)
                if len(hits)==1:return hits[0],"solution_raoult",f"ideal mixture Raoult p_i=x_i p_i*; x_{b}={x_b}; total=sum p_i; y_{vap}=p_{vap}/total",str(values)
