# SPDX-License-Identifier: Apache-2.0
"""Parameterized classical and quantum scaling laws for explicit inputs."""
import math
import re
from .stellar_relations import text, N, value, n, one, match_numeric
from .quantum_linear import mathtext, _single

C=299792458.0


def conjunction(s,choices):
    if not re.search(r'\b(?:triple|multiple|simultaneous) transit\b|\ball planets transit\b',s,re.I) or not re.search(r'\borbital periods?\b',s,re.I) or not re.search(r'\b(?:periodicity|how often|repeat|common period)\b',s,re.I): return ()
    span=one(r'\borbital periods?\s+(?:of|are|=)\s*(\d+(?:\s*,\s*\d+)*\s*(?:,?\s*and\s*\d+)?)\s*(days?|hours?|years?)\b',s)
    if span is None:return ()
    nums=[int(v) for v in re.findall(r'\d+',span[0])]
    if not 2<=len(nums)<=8 or min(nums)<=0:return ()
    period=math.lcm(*nums);hits=[]
    for i,c in enumerate(choices):
        m=re.fullmatch(r'\s*([~≈]?\s*\d+(?:\.\d+)?)\s*(days?|hours?|years?)?\s*',c,re.I)
        if not m:continue
        if m[2] and m[2].lower().rstrip('s')!=span[1].lower().rstrip('s'):continue
        if math.isclose(value(m[1]),period,rel_tol=1e-8):hits.append(i)
    return _single(hits,'commensurate_orbital_period_recurrence',f'{period} {span[1]}',('recurrence of an initial simultaneous transit','least common multiple of explicitly commensurate periods'))


def relativistic_decay_speed(s,choices):
    if not re.search(r'\b(?:muon|unstable particle)\b',s,re.I) or not re.search(r'\b(?:lifetime|proper time)\b',s,re.I) or not re.search(r'\b(?:speed|velocity)\b',s,re.I) or not re.search(r'\b(?:travels|travelled|covers)\b',s,re.I):return ()
    dist=one(rf'\b(?:distance|length)\s+(?:of|=|is)\s*({N})\s*(m|km)\b',s)
    if not dist:return ()
    d=float(dist[0])*(1000 if dist[1].lower()=='km' else 1)
    t=one(r'\b(?:lifetime|proper time)(?:\s+of\s+[^.!?]{1,40}?)?\s+(?:is|of|=)\s*([^,;?]{1,45}?)\s*(?:sec(?:onds?)?|s)\b',s)
    if not t:return ()
    try:tau=value(t)
    except (ValueError,SyntaxError,ArithmeticError):return ()
    if not (d>0 and tau>0):return ()
    x=d/(C*tau);beta=x/math.hypot(1,x);hits=[]
    for i,c in enumerate(choices):
        a=mathtext(c).strip();m=re.fullmatch(r'\s*(.*?)\s*(c|m/s|m\s*s\^?-?1|km/s)\s*',a,re.I)
        if not m:continue
        try:v=value(m[1])
        except (ValueError,SyntaxError,ArithmeticError):continue
        if m[2].lower()=='c': b=v
        elif m[2].lower()=='km/s': b=v*1000/C
        else:b=v/C
        if math.isclose(b,beta,rel_tol=.012):hits.append(i)
    return _single(hits,'proper_lifetime_relativistic_speed',f'beta={beta:.12g}',('d=beta gamma c tau0','beta=x/sqrt(1+x^2)'))


def delta_bound(s,choices):
    if not re.search(r'\b(?:dirac delta|delta function)\b',s,re.I) or not re.search(r'\b(?:bound|bound state)\b',s,re.I) or not re.search(r'\bprobability\b',s,re.I):return ()
    raw=mathtext(s);q=re.sub(r'\s+','',raw)
    if not re.search(r'V\(x\)=-α(?:δ|\\delta)\(x\)',q) or not re.search(r'\|x\|<x_?0',q):return ()
    p=one(r'\b(?:equal to|equals|is)\s*((?:\d+/\d+)|(?:0\.\d+))\b',s)
    if p is None:return ()
    prob=value(p)
    if not 0<prob<1:return ()
    coefficient=-math.log1p(-prob)/2;hits=[]
    for i,c in enumerate(choices):
        a=mathtext(c).strip();a=re.sub(r'\s+','',a)
        m=re.fullmatch(r'(.*?)\[hbar\^\{?2\}?/(\d+(?:\.\d+)?)?mα\]',a)
        if not m:continue
        try:fact=value(m[1])/(float(m[2]) if m[2] else 1.)
        except (ValueError,SyntaxError,ArithmeticError):continue
        if math.isclose(fact,coefficient,rel_tol=1e-9):hits.append(i)
    return _single(hits,'attractive_delta_bound_position_quantile',f'{coefficient:.12g} hbar^2/(m alpha)',('kappa=m alpha/hbar^2','P(abs(x)<x0)=1-exp(-2 kappa x0)','invert the normalized probability'))


def polynomial_bump(s,choices):
    if not re.search(r'\bexpectation value\b[^?]{0,100}\bmomentum squared\b|\bexpectation value of the momentum squared\b',s,re.I):return ()
    raw=mathtext(s);q=re.sub(r'\s+','',raw)
    # Explicit continuous compact-supported polynomial: a dimensionless even
    # power of x/b with a single vanishing boundary factor.
    m=re.search(r'\(b\^\{?(\d+)\}?-x\^\{?(\d+)\}?\).*?-b<x<b',q,re.I)
    if not m or m[1]!=m[2] or not re.search(r'=0outside',q,re.I):return ()
    k=int(m[1]);
    if not 2<=k<=12 or k%2:return ()
    # p^2 quadratic form = hbar^2 integral |psi'|^2 / integral |psi|^2.
    # Integrate the polynomial exactly in u=x/b, constants cancel.
    norm=2*(1-2/(k+1)+1/(2*k+1)); deriv=2*k*k/(2*k-1);ans=deriv/norm
    hits=[]
    for i,c in enumerate(choices):
        a=mathtext(c).strip().replace(' ','');m=re.fullmatch(r'(.*?)\*?\(hbar/(\d*)b\)\^\{?2\}?',a)
        if not m:continue
        try:z=value(m[1].rstrip('*'))/(float(m[2])**2 if m[2] else 1.)
        except (ValueError,SyntaxError,ArithmeticError):continue
        if math.isclose(z,ans,rel_tol=1e-9):hits.append(i)
    return _single(hits,'compact_polynomial_momentum_quadratic_form',f'{ans:.12g} (hbar/b)^2',('continuous zero trace at finite support boundaries','normalize by integral |psi|^2','integrate |d psi/dx|^2'))


def find_physics_relations(question,choices):
    s=' '.join(text(question).split());out=[]
    for f in (conjunction,relativistic_decay_speed,delta_bound,polynomial_bump):
        try:out.extend(f(s,choices))
        except (ValueError,SyntaxError,ArithmeticError,TypeError,IndexError):pass
    return tuple(out)
