# SPDX-License-Identifier: Apache-2.0
"""Ideal binary equilibrium and relative vapor pressure, with bound components."""
from fractions import Fraction as F
import re
from mmlu_thermal import _clean, _N


def _pick(c, rule, value, unit, trace):
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(rf'({_N}) *({unit})',s)
        if m:
            step=F(1,10**len(m[1].partition('.')[2]))
            # No nearest-choice fallback; use displayed numerical precision.
            if abs(F(m[1])-value)<step/2:hits.append(i)
    if len(hits)==1:return hits[0],'phase_'+rule,trace,str(value)


def infer(question, choices):
    if not re.search(r'vapou?r pressure',question,re.I) or len(question)>1000:return None
    q=_clean(question).replace('vapour','vapor'); c=tuple(_clean(s) for s in choices)
    try:
        if m:=re.fullmatch(rf'solvents ([a-z]+) and ([a-z]+) form an ideal solution\. solvent \1 has a vapor pressure of ({_N}) (torr|kpa|atm|mmhg) at room temperature\. at the same temperature, solvent \2 has a vapor pressure of ({_N}) \4\. what is the vapor pressure of a mixture where the mol fraction of ([a-z]+) is ({_N})',q):
            a,b,p,u,r,known,x=m.groups();p,r,x=map(F,(p,r,x))
            if a!=b and known in (a,b) and min(p,r)>0 and 0<=x<=1:
                xa=x if known==a else 1-x
                return _pick(c,'raoult_binary',xa*p+(1-xa)*r,u,f'P=x_a P_a*+(1-x_a)P_b*; x_a={xa}, P_a*={p}, P_b*={r}')
        if m:=re.fullmatch(rf'a solution of ({_N}) g of a non-volatile solute in ({_N}) g of ([a-z]+) at ([+-]?{_N}°c) has a vapor pressure ({_N}) (torr|kpa|atm|mmhg) lower than the vapor pressure of pure \3\. what is the mol fraction of solute\? vapor pressure of \3 at \4=({_N}) \6',q):
            mass,solvent=map(F,(m[1],m[2]));delta,p=map(F,(m[5],m[7]))
            if min(mass,solvent,delta)>0 and delta<p:
                return _pick(c,'relative_lowering',delta/p,'',f'Raoult relative pressure lowering x_solute=deltaP/P*={delta}/{p}')
        if m:=re.fullmatch(rf'at ({_N})\.? k, the vapor pressure of ([a-z]+) is ({_N})\.? (torr|kpa|atm|mmhg) and that of ([a-z]+) is ({_N})\.? \4\. calculate the vapor pressure of a solution for which x_\{{\\text \{{([a-z]+) *\}}\}}=({_N}) assuming ideal behavior',q):
            t,a,p,u,b,r,known,x=m.groups();t,p,r,x=map(F,(t,p,r,x))
            if a!=b and known in (a,b) and min(t,p,r)>0 and 0<=x<=1:
                xa=x if known==a else 1-x
                return _pick(c,'raoult_binary',xa*p+(1-xa)*r,u,f'P=x_a P_a*+(1-x_a)P_b*; x_a={xa}, P_a*={p}, P_b*={r}')
    except (ValueError,ArithmeticError):return None
