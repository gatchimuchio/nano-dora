# SPDX-License-Identifier: Apache-2.0
"""Closed mechanical work models with explicit weight, direction and units."""
from fractions import Fraction as F
import re
from mmlu_thermal import _clean,_N


def _select(choices,value,unit,rule,trace):
    hits=[]
    for i,c in enumerate(choices):
        c=re.sub(r'\\mathrm\{~?([a-z-]+)\}',r'\1',_clean(c))
        m=re.fullmatch(rf'([+-]?{_N}) *({unit})',c)
        if m and F(m[1])==value:hits.append(i)
    if len(hits)==1:return hits[0],'work_'+rule,trace,str(value)


def infer(question,choices):
    if not re.search(r'\bwork\b',question,re.I) or len(question)>1200:return None
    q=_clean(question)
    try:
        # Constant weight: elapsed time affects power, not work.
        if m:=re.fullmatch(rf'an? ({_N})-lb ([a-z]+) climbs a (?:tree|ladder|wall) to a height of ({_N}) ft\. find the work done if the \2 reaches that height in ({_N}) s',q):
            w,h,t=map(F,(m[1],m[3],m[4]))
            if min(w,h,t)>0:return _select(choices,w*h,'ft-lb|lb-ft','lift',f'W=weight*vertical rise={w}*{h}; elapsed time only affects power')
        if m:=re.fullmatch(rf'(?:show how to approximate the required work by a riemann sum\. then express the work as an integral and evaluate it\. )?a cable that weighs ({_N}) lb/ft is used to lift ({_N}) lb of [a-z ]+ up a (?:mine )?shaft ({_N}) ft deep\. find the work done',q):
            rho,w,h=map(F,m.groups())
            if min(rho,w,h)>0:return _select(choices,w*h+rho*h*h/2,'ft-lb|lb-ft','cable',f'integrate load + remaining cable weight, W={w}*{h}+{rho}*{h}^2/2')
        signed=rf'([+-]? *{_N})'
        vector=rf'{signed} *\\mathbf\{{i\}}{signed} *\\mathbf\{{j\}}{signed} *\\mathbf\{{k\}}'
        point=rf'\({signed}, *{signed}, *{signed}\)'
        if m:=re.fullmatch(rf'find the work done by a force \\mathbf\{{f\}}={vector} that moves an object from the point {point} to the point {point} along a straight line\. the distance is measured in meters and the force in newtons',q):
            a,b,c,d,e,f,g,h,i=map(lambda x:F(x.replace(' ','')),m.groups()); val=a*(g-d)+b*(h-e)+c*(i-f)
            return _select(choices,val,'j','dot_product',f'constant force dot displacement: ({a},{b},{c})·({g-d},{h-e},{i-f})')
    except (ValueError,ArithmeticError):return None
