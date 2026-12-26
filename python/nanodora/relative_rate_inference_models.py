# SPDX-License-Identifier: Apache-2.0
"""Infer an explicitly postulated rate power law from dimensionless observations.

All observations are ratios relative to a stated reference, not actionable
chemical reaction or experimental instructions.
"""
import math
import re
from fractions import Fraction
from itertools import product
from .bulk_observation_support import sections,fractions,matrix,request_unit,result,reader
from .quantity_laws import _DIMLESS


def _order(q,finite=False):
    p=sections(q,('relative initial rate power law model','dimensionless rate order model','relative reaction rate model'),
               ('reactant labels','concentration ratio rows','rate ratios'),('prediction ratios',))
    if not p:return None
    f,ask=p;names=tuple(x.strip() for x in f['reactant labels'].strip('[]').split(','))
    a=matrix(f['concentration ratio rows']);b=fractions(f['rate ratios']);n=len(names)
    if not 1<=n<=4 or len(set(names))!=n or not all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',x) for x in names):return None
    if not a or not b or len(a)!=len(b) or len(a)<n or len(a[0])!=n or min(b)<=0 or min(x for row in a for x in row)<=0:return None
    # Real-order identifiability by isolated comparisons: if an input
    # coordinate alone differs between a pair of observation rows (or
    # from the unit reference), its exponent is uniquely determined.
    # Verify exact squared ratios; support half-integer orders in [-3,4].
    candidate=tuple(Fraction(x,2) for x in range(-6,9))
    allrows=((Fraction(1),)*n,)+a;allrates=(Fraction(1),)+b
    possible=[set(candidate) for _ in names];observed=set()
    for i,row in enumerate(allrows):
        for j in range(i):
            prev=allrows[j];changed=[k for k,(x,y) in enumerate(zip(row,prev)) if x!=y]
            if len(changed)!=1:continue
            k=changed[0];observed.add(k);r=row[k]/prev[k];v=(allrates[i]/allrates[j])**2
            possible[k]={e for e in possible[k] if r**int(2*e)==v}
    if any(not p for p in possible):return None
    if len(observed)==n:
        if any(len(p)!=1 for p in possible):return None
        orders=tuple(next(iter(p)) for p in possible)
        if any(_term(row,orders)!=r*r for row,r in zip(a,b)):return None
        method='each reactant order identified by a single-coordinate contrast and every original row verified exactly'
    else:
        # If isolated comparisons lack rank, a declared finite parameter
        # domain is necessary for uniqueness; otherwise abstain.
        if not finite:return None
        sols=[]
        for orders in product(*(sorted(p) for p in possible)):
            if all(_term(row,orders)==r*r for row,r in zip(a,b)):sols.append(orders)
            if len(sols)>1:return None
        if len(sols)!=1:return None
        orders=sols[0];method='unique finite-grid tuple of half-integer orders from -3 to 4'
    label,u=(ask,None) if re.fullmatch(r"(?:reaction order|order) (?:of|in|with respect to) [A-Za-z][A-Za-z0-9_]*",ask,re.I) else request_unit(ask)
    mt=re.fullmatch(r'(?:reaction order|order) (?:with respect to|of|in) ([A-Za-z][A-Za-z0-9_]*)',label,re.I)
    tr=(f'labels={names}; relative concentration rows={a}; relative rates={b}',
        f'exponent tuple={orders}; {method}; exact verification of squared relative-rate ratios')
    if mt and mt[1] in names and 'prediction ratios' not in f:v=orders[names.index(mt[1])]
    elif label.casefold() in ('overall order','total order','overall reaction order') and 'prediction ratios' not in f:v=sum(orders)
    elif label.casefold() in ('predicted rate ratio','relative predicted rate','predicted relative rate') and 'prediction ratios' in f:
        x=fractions(f['prediction ratios'])
        if not x or len(x)!=n or min(x)<=0:return None
        v=math.sqrt(float(_term(x,orders)));tr+=(f'prediction ratios={x}; relative predicted rate={v}',)
    else:return None
    return result('relative_rate_power_law_inference',v,_DIMLESS,'1',tr,u)


def _term(row,orders):
    out=Fraction(1)
    for x,e in zip(row,orders):out*=x**int(2*e)
    return out


def find_relative_rate_inference_models(question,choices):
    if not isinstance(question,str) or len(question)>3500:return ()
    finite=bool(re.search(r'\(half-integer orders from -3 to 4\)',question,re.I))
    q=re.sub(r'\s*\(half-integer orders from -3 to 4\)', '', question,flags=re.I)
    return reader(q,choices,(lambda x:_order(x,finite),))
