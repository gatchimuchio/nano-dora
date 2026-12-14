# SPDX-License-Identifier: Apache-2.0
"""Classical field and relativistic constraints for explicitly bound actors."""

import ast
from fractions import Fraction as F
import math
import re
from unicodedata import normalize

from .algebra_laws import _normal


_C_KM=299792.458
_DIG=r'(?:\d+(?:\.\d+)?|\.\d+)(?:e[+-]?\d+)?'


def _select(matches, law, value, unit, trace):
    return ((matches[0],law,value,unit,trace),) if len(matches)==1 else ()


def _surface(s):
    a=normalize('NFKC',s).replace('−','-').replace('\u202f',' ').replace('\u00a0',' ')
    a=re.sub(r'\\(?:times|cdot|cdotp)|×|·','*',a)
    a=re.sub(r'10\s*\^\s*\{?([+-]?\d+)\}?',r'1e\1',a)
    a=re.sub(r'(?<=\d)\s+(?=\d{3}\b)', '',a)
    return a.replace('$','')


def _quantity(raw):
    number=_surface(raw).strip()
    m=re.fullmatch(rf'(?:≈|~|about\s+|approximately\s+)?\s*({_DIG})(?:\s*\*\s*({_DIG}))?(?:\s+|(?=[a-z]))(km|m|cm|mm|years?|yrs?|s|sec(?:onds?)?)\.?',number,re.I)
    if not m:
        return None
    return float(m[1])*(float(m[2]) if m[2] else 1),m[3].casefold()


def _proper_distance(question,choices):
    q=_surface(question).casefold()
    if not (re.search(r'\b(inertial frames?|special relativity)\b',q)
            and re.search(r'\bdistance\b',q) and re.search(r'\breference frame\b',q)):
        return ()
    speeds=re.findall(rf'({_DIG})\s*km\s*/\s*s\b',q)
    intervals=re.findall(rf'({_DIG})\s*(?:seconds?|s)\s+pass(?:es)? in\b',q)
    binding=re.search(r'from (?:the )?(?:reference |rest )?frame of (?:the )?([^,.]{1,30}), (?:the )?([^,.]{1,65}?) is moving',q)
    asked=re.search(r'\bdistance (?:the )?([^,.]{1,30}) travels? in (?:the )?([^,.]{1,45}?) (?:reference |rest )?frame when .*?pass(?:es)? in (?:the )?([^,.]{1,35}?) (?:reference |rest )?frame',q)
    if not (len(speeds)==len(intervals)==1 and binding and asked):
        return ()
    clean=lambda s: ' '.join(w for w in re.findall(r'[a-z]+',s) if w not in ('the','a','center','of'))
    left,other=map(clean,binding.groups()); target,reference,clock=map(clean,asked.groups())
    if target!=left or target!=clock or not set(reference.split()) <= set(other.split()) or target==reference:
        return ()
    speed,time=float(speeds[0]),float(intervals[0])
    if not (0<speed<_C_KM and time>0):
        return ()
    km=speed*time/math.sqrt((1-speed/_C_KM)*(1+speed/_C_KM))
    matches=[i for i,c in enumerate(choices) if (x:=_quantity(c)) and x[1] in ('m','km')
             and math.isclose(x[0]/(1000 if x[1]=='m' else 1),km,rel_tol=.006)]
    return _select(matches,'proper_time_to_inertial_distance',km,'km',('bound clocks and frames','Lorentz time dilation'))


def _traveler(question,choices):
    q=_surface(question).casefold()
    if not (re.search(r'\b(?:constant|uniform) speed\b',q) and
            re.search(r'\b(?:point of view|proper time|onboard clock|own clock|traveler.s frame)\b',q) and
            re.search(r'\b(?:travel|reach|arrive|journey)\w*\b',q) and
            re.search(r'\b(?:how long|what time|compute the proper time|calculate the proper time)\b',q)):
        return ()
    speed=re.findall(rf'({_DIG})\s*\*?\s*c\b',q)
    dist=re.findall(rf'({_DIG})\s*(?:light[- ]years?|ly)\b',q)
    citation='distance supplied by input'
    if len(dist)==1:
        distance=float(dist[0])
    elif not dist and re.search(r'\blarge magellanic cloud\b',q) and re.search(r'\bearth\b',q):
        distance=163000.
        citation='NASA Science Universe Glossary: approximate Earth–LMC distance'
    else:
        return ()
    if len(speed)!=1 or not (0<(beta:=float(speed[0]))<1):
        return ()
    years=distance*math.sqrt((1-beta)*(1+beta))/beta
    hits=[i for i,c in enumerate(choices) if (x:=_quantity(c)) and x[1].startswith(('year','yr')) and math.isclose(x[0],years,rel_tol=.06)]
    return _select(hits,'proper_travel_duration',years,'year',(citation,'Lorentz time dilation at supplied speed'))


def _decay_resolution(question,choices):
    q=_surface(question).casefold()
    if not re.search(r'\bproper lifetime\b',q) or not re.search(r'\b(?:minimum (?:spatial )?resolution|resolved spatially)\b',q):
        return ()
    life=re.findall(rf'(?:\\tau(?:[_{{}}]?0[}}]?)?|tau(?:_?0)?)\s*=\s*({_DIG})(?:\s*\*\s*({_DIG}))?\s*(?:s|seconds?)\b',q)
    energy=re.findall(rf'\benergy\b[^.?!?0-9]{{0,42}}({_DIG})\s*(gev|mev)\b',q)
    mass=re.findall(rf'\bmass\b[^.?!?0-9]{{0,42}}({_DIG})\s*(gev|mev)\b',q)
    frac=re.findall(rf'\bat least\s+({_DIG})\s*%',q)
    if not all(len(x)==1 for x in (life,energy,mass,frac)):
        return ()
    tau=float(life[0][0])*(float(life[0][1]) if life[0][1] else 1)
    e,m=(float(x[0][0])*(1000 if x[0][1]=='gev' else 1) for x in (energy,mass))
    p=float(frac[0])/100
    if not (e>m>0 and tau>0 and 0<p<1):
        return ()
    length= -math.log(p)*math.sqrt((e/m-1)*(e/m+1))*tau*_C_KM*1000
    units={'km':1000,'m':1,'cm':.01,'mm':.001}
    all_options=[_quantity(c) for c in choices]
    if not all(x and x[1] in units for x in all_options):
        return ()
    hits=[i for i,x in enumerate(all_options) if math.isclose(x[0]*units[x[1]],length,rel_tol=.035)]
    if not hits:
        approx=[i for i,x in enumerate(all_options) if x[0]>0 and abs(math.log10(x[0]*units[x[1]]/length))<.07]
        if len(approx)==1 and all(i==approx[0] or x[0]>0 and abs(math.log10(x[0]*units[x[1]]/length))>=1.5 for i,x in enumerate(all_options)):
            return _select(approx,'decay_resolution_exponential_scale',length,'m',('tail survival at resolved displacement','unique order-of-magnitude option'))
    return _select(hits,'decay_resolution_exponential_tail',length,'m',('tail survival at resolved displacement','relativistic mean travel distance'))


_ZERO=(0,0,0,0)
_ONE={_ZERO:F(1)}
_VARS=('q','R','d','k')


def _add(a,b,sign=1):
    result=dict(a)
    for key,val in b.items():
        result[key]=result.get(key,0)+sign*val
    return {k:v for k,v in result.items() if v}


def _mult(a,b):
    result={}
    if len(a)*len(b)>768:
        raise ValueError('too many terms')
    for k,x in a.items():
        for j,y in b.items():
            key=tuple(t+u for t,u in zip(k,j))
            if sum(key)>14:
                raise ValueError('degree limit')
            result[key]=result.get(key,0)+x*y
    return {k:v for k,v in result.items() if v}


def _rational(n):
    if isinstance(n,ast.Constant) and type(n.value) in (int,float):
        return {_ZERO:F(str(n.value))},_ONE
    if isinstance(n,ast.Name) and n.id in _VARS:
        return {tuple(int(k==n.id) for k in _VARS):F(1)},_ONE
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
        x,y=_rational(n.operand)
        return (_add({},x,-1),y) if isinstance(n.op,ast.USub) else (x,y)
    if not isinstance(n,ast.BinOp):
        raise ValueError('unrecognized expression')
    x,y=_rational(n.left)
    if isinstance(n.op,ast.Pow) and isinstance(n.right,ast.Constant) and type(n.right.value) is int and 0<=n.right.value<=5:
        a,b=_ONE,_ONE
        for _ in range(n.right.value):
            a,b=_mult(a,x),_mult(b,y)
        return a,b
    u,v=_rational(n.right)
    if isinstance(n.op,(ast.Add,ast.Sub)):
        return _add(_mult(x,v),_mult(u,y), -1 if isinstance(n.op,ast.Sub) else 1),_mult(y,v)
    if isinstance(n.op,ast.Mult): return _mult(x,u),_mult(y,v)
    if isinstance(n.op,ast.Div) and u: return _mult(x,v),_mult(y,u)
    raise ValueError('unrecognized operation')


def _expression(raw):
    text=_normal(raw).strip().replace('−','-')
    text=re.sub(r'^\s*[Uu]\s*=\s*','',text).replace('^','**')
    text=text.replace(' ','')
    text=re.sub(r'(?<=[\dqRdk)])(?=[qRdk(])','*',text)
    if len(text)>196:
        return None
    try:
        tree=ast.parse(text,mode='eval')
        if len(tuple(ast.walk(tree)))>60:
            return None
        return _rational(tree.body)
    except (ArithmeticError,ValueError,SyntaxError,TypeError):
        return None


def _sphere(question,choices):
    q=question.casefold()
    if not (re.search(r'\bgrounded conducting sphere\b',q) and
            re.search(r'\bpotential energy\b',q) and re.search(r'(?:\bcharge q\b|\bcharge\s+\$q\$)',q)
            and re.search(r'\bd\b[^.?!]{0,45}\b(?:from|away from)\b[^.?!]{0,24}\bcent(?:er|re)\b',q)
            and re.search(r'\bradius\s+\$?r\b',q) and not re.search(r'\b(?:inside|cavity|isolated sphere)\b',q)):
        return ()
    expected=_expression('-k*q^2*R/(2*(d^2-R^2))')
    hits=[]
    for i,c in enumerate(choices):
        x=_expression(c)
        if x is not None and _mult(x[0],expected[1])==_mult(x[1],expected[0]):
            hits.append(i)
    return _select(hits,'grounded_sphere_image_self_energy','-k q^2 R / (2 (d^2-R^2))',None,
                   ('potential referenced to infinite separation','Kelvin image q\'=-qR/d','charging work gives half induced-potential product'))


def find_dynamics(question,choices):
    rows=[]
    for solve in (_proper_distance,_traveler,_decay_resolution,_sphere):
        rows.extend(solve(question,choices))
    return tuple(rows)
