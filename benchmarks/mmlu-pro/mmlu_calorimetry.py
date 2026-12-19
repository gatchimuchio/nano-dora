# SPDX-License-Identifier: Apache-2.0
"""Molar calorimetry for a stated ideal gas and bounded thermal process."""
from fractions import Fraction as F
import re
from mmlu_thermal import _clean,_N

_PREFIX = r"(?:assume (?:that )?all gases are perfect unless stated otherwise\. (?:note that 1 atm=1\.013 25 bar\. )?unless otherwise stated, thermodynamic data are for 298\.15 k\. )?"
_R = F('8.31446261815324')


def infer(question, choices):
    if not re.search(r"\bmolar heat capacit",question,re.I) or len(question)>1200:
        return None
    q=_clean(question)
    m=re.fullmatch(_PREFIX+rf"when ({_N}) (j|kj) of energy is supplied as heat to ({_N}) mol ([a-z0-9]+)\(g\) at constant (pressure|volume), the temperature of the sample increases by ({_N}) k\. calculate the molar heat capacit(?:y|ies) at constant (pressure|volume)(?: of the gas)?",q)
    if m is None:return None
    try:
        heat,amount,delta=map(F,(m[1],m[3],m[6]))
        if min(heat,amount,delta)<=0:return None
        heat*=1000 if m[2]=='kj' else 1
        v=heat/(amount*delta)
        if m[5]!=m[7]:
            if not q.startswith('assume'):
                return None
            v += _R if m[7]=='pressure' else -_R
        if v<=0:return None
        hits=[]
        for i,choice in enumerate(choices):
            match=re.fullmatch(rf"({_N}) *(j|kj) k\^-1 mol\^-1",_clean(choice))
            if not match:continue
            raw=match[1];scale=1000 if match[2]=='kj' else 1
            digits=len(raw.partition('.')[2]); step=F(scale,10**digits)
            if abs(F(raw)*scale-v)<step/2:hits.append(i)
        if len(hits)==1:
            return hits[0],'calorimetry_molar',f'Q/(n*dT)={heat}/({amount}*{delta}); measured C_{m[5]}, requested C_{m[7]}; ideal gas Cp-Cv=R if conversion needed',str(v)
    except (ValueError,ArithmeticError):return None
